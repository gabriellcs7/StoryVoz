import array
import math
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
import colocar_no_video as cv
import frases_guardadas

TAXA = 24000


def tom(caminho, segundos, frequencia=440, volume=8000):
    amostras = array.array("h", (int(volume * math.sin(2 * math.pi * frequencia * n / TAXA))
                                 for n in range(int(segundos * TAXA))))
    with wave.open(str(caminho), "wb") as audio:
        audio.setparams((1, 2, TAXA, 0, "NONE", ""))
        audio.writeframes(amostras.tobytes())


class ColocarTest(unittest.TestCase):
    def setUp(self):
        temporaria = tempfile.TemporaryDirectory()
        self.addCleanup(temporaria.cleanup)
        self.pasta = Path(temporaria.name)

    def test_acha_falas_que_nao_cabem(self):
        sobras = cv.achar_sobras([0, 2, 5], [2, 3.5, 1], 5.5)
        self.assertEqual(sobras, [(2, 0.5, 3), (3, 0.5, 0.5)])

    def test_cada_fala_entra_no_tempo_exato(self):
        fala, trilha = self.pasta / "fala.wav", self.pasta / "trilha.wav"
        tom(fala, 0.5)
        cv.montar_trilha([fala, fala], [0.25, 2], 3, trilha)
        amostras, taxa = cv.ler_wav(trilha)
        self.assertEqual(len(amostras), 3 * taxa)
        fortes = [n / taxa for n, valor in enumerate(amostras) if abs(valor) > 500]
        self.assertAlmostEqual(fortes[0], 0.25, delta=0.002)
        self.assertAlmostEqual(min(t for t in fortes if t > 1), 2, delta=0.002)
        self.assertAlmostEqual(fortes[-1], 2.5, delta=0.002)

    def montar(self, som, tempos="[0:00.5] Oi.\n[0:02] Tchau.\n"):
        video, texto = self.pasta / "v.mp4", self.pasta / "r.txt"
        entrada = ["-f", "lavfi", "-i", "sine=200:d=4"] if som else []
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=blue:s=64x64:d=4:r=10",
                        *entrada, "-pix_fmt", "yuv420p", str(video)], check=True)
        texto.write_text(tempos, encoding="utf-8")
        tom(self.pasta / "fala.wav", 0.8)
        guardadas = frases_guardadas.Guardadas(self.pasta / "n-frases", "x", "male", "pt")
        for numero, frase in enumerate(("Oi.", "Tchau."), 1):
            guardadas.guardar(numero, frase, frase, [(self.pasta / "fala.wav", [])], 1, 1)
        return subprocess.run(
            [sys.executable, str(RAIZ / "scripts/colocar_no_video.py"), str(video), str(texto),
             str(self.pasta / "n.mp3"), "--saida", str(self.pasta / "novo.mp4"),
             "--legendas", str(self.pasta / "l.srt")],
            capture_output=True, text=True, encoding="utf-8")

    @unittest.skipUnless(shutil.which("ffmpeg"), "precisa do ffmpeg")
    def test_cria_o_video_com_e_sem_som_original(self):
        for som in (True, False):
            with self.subTest(som=som):
                self.setUp()
                resultado = self.montar(som)
                self.assertEqual(resultado.returncode, 0, resultado.stderr)
                duracao, tem_som = cv.examinar(self.pasta / "novo.mp4")
                self.assertAlmostEqual(duracao, 4, delta=0.1)
                self.assertTrue(tem_som)
                self.assertIn("00:00:02,", (self.pasta / "l.srt").read_text(encoding="utf-8"))

    @unittest.skipUnless(shutil.which("ffmpeg"), "precisa do ffmpeg")
    def test_nao_cria_o_video_se_a_fala_nao_cabe(self):
        resultado = self.montar(False, "[0:00.5] Oi.\n[0:01] Tchau.\n")
        self.assertEqual(resultado.returncode, 1)
        self.assertIn("1. passa 0.3s: Oi.", resultado.stdout)
        self.assertFalse((self.pasta / "novo.mp4").exists())


if __name__ == "__main__":
    unittest.main()
