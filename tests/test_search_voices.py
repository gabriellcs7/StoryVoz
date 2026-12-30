import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "search_voices.py"
sys.path.insert(0, str(SCRIPT.parent))
from search_voices import escolher_amostra, montar_url, resumir


class BuscarTest(unittest.TestCase):
    def test_url_ignora_filtros_vazios(self):
        url = montar_url(sotaque_local="")
        self.assertIn("language=pt", url)
        self.assertNotIn("locale", url)
        self.assertNotIn("gender", url)

    def test_url_inclui_genero(self):
        self.assertIn("gender=female", montar_url(genero="female"))

    def test_resumir_mantem_campos_e_descarta_extras(self):
        voz = resumir({"voices": [{"name": "Voz", "extra": 1}]})[0]
        self.assertEqual(voz["name"], "Voz")
        self.assertIsNone(voz["preview_url"])
        self.assertNotIn("extra", voz)

    def test_amostra_prefere_pt_br(self):
        voz = {"preview_url": "principal", "verified_languages": [
            {"language": "pt", "locale": "pt-PT", "preview_url": "portugal"},
            {"language": "pt", "locale": "pt-BR", "preview_url": "brasil"},
        ]}
        self.assertEqual(escolher_amostra(voz), ("brasil", "pt-BR"))

    def test_amostra_aceita_outro_portugues(self):
        voz = {"verified_languages": [
            {"language": "pt", "locale": "pt-PT", "preview_url": "portugal"},
        ]}
        self.assertEqual(escolher_amostra(voz), ("portugal", "pt"))

    def test_amostra_usa_principal_como_reserva(self):
        voz = {"preview_url": "principal", "verified_languages": [
            {"language": "en", "preview_url": "ingles"},
            {"language": "pt", "preview_url": None},
        ]}
        self.assertEqual(escolher_amostra(voz), ("principal", "principal"))

    def test_url_so_assume_brasil_para_portugues(self):
        self.assertIn("locale=pt-BR", montar_url())
        for idioma in ("en", "es", "fr", "it"):
            url = montar_url(idioma=idioma)
            self.assertIn(f"language={idioma}", url)
            self.assertNotIn("locale", url)

    def test_amostra_segue_o_idioma_escolhido(self):
        voz = {"preview_url": "principal", "verified_languages": [
            {"language": "pt", "locale": "pt-BR", "preview_url": "brasil"},
            {"language": "es", "locale": "es-MX", "preview_url": "mexico"},
        ]}
        self.assertEqual(escolher_amostra(voz, "es"), ("mexico", "es"))
        self.assertEqual(escolher_amostra(voz, "es", "es-MX"), ("mexico", "es-MX"))
        self.assertEqual(escolher_amostra(voz, "it"), ("principal", "principal"))

    def test_quantidade_fora_do_limite(self):
        for valor in ("0", "101"):
            with self.subTest(quantidade=valor):
                resultado = subprocess.run(
                    [sys.executable, str(SCRIPT), "--quantidade", valor],
                    capture_output=True, text=True, encoding="utf-8",
                )
                self.assertEqual(resultado.returncode, 2)
                self.assertIn("entre 1 e 100", resultado.stderr)


if __name__ == "__main__":
    unittest.main()
