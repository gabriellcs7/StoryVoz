import base64
import io
import json
import math
import os
import shutil
import struct
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import gemini
import generate_audio


class GeminiTest(unittest.TestCase):
    def test_request(self):
        request = gemini.build_request("Oi.", "Puck", "secret", "lite", "cheerful")
        body = json.loads(request.data)
        self.assertEqual(body["model"], "gemini-3.8-flash-lite-tts")
        self.assertEqual(body["generation_config"]["speech_config"], [{"voice": "Puck"}])
        speech = body["input"][0]["content"][0]
        self.assertEqual((speech["text"], speech["annotations"][0]["style"]), ("Oi.", "cheerful"))
        # The key goes in the header: in the address, it could show up in logs.
        self.assertNotIn("secret", request.full_url + request.data.decode())

    def test_without_style_sends_no_instruction(self):
        body = json.loads(gemini.build_request("Oi.", "Kore", "x").data)
        self.assertNotIn("annotations", body["input"][0]["content"][0])

    def test_extracts_the_audio(self):
        response = {"steps": [{"type": "user_input"}, {"type": "model_output", "content": [
            {"type": "audio", "data": base64.b64encode(b"RIFF").decode()}]}]}
        self.assertEqual(gemini.extract_audio(json.dumps(response)), b"RIFF")
        with self.assertRaisesRegex(ValueError, "without audio"):
            gemini.extract_audio('{"steps": []}')

    @unittest.skipUnless(shutil.which("ffmpeg"), "precisa do ffmpeg")
    def test_generates_from_request_to_mp3(self):
        sound = io.BytesIO()
        with wave.open(sound, "wb") as file:
            file.setparams((1, 2, 24000, 0, "NONE", ""))
            file.writeframes(b"".join(struct.pack("<h", int(6000 * math.sin(n / 9)))
                                      for n in range(48000)))
        response = json.dumps({"steps": [{"content": [
            {"type": "audio", "data": base64.b64encode(sound.getvalue()).decode()}]}]})
        with tempfile.TemporaryDirectory() as folder:
            script_path, output = Path(folder, "r.txt"), Path(folder, "n.mp3")
            script_path.write_text("Olá.", encoding="utf-8")
            arguments = ["x", str(script_path), "--tool", "gemini", "--voice", "Puck",
                         "--output", str(output), "--no-dictionary"]
            with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "x"}), \
                    mock.patch.object(sys, "stdout"), mock.patch.object(sys, "stderr"), \
                    mock.patch("generate_audio.download", return_value=response) as download:
                with mock.patch.object(sys, "argv", arguments):
                    with self.assertRaisesRegex(SystemExit, "goes to Google"):
                        generate_audio.main()
                download.assert_not_called()
                with mock.patch.object(sys, "argv", arguments + ["--confirm"]):
                    generate_audio.main()
            self.assertGreater(output.stat().st_size, 1000)
            self.assertEqual(len(list(Path(folder).iterdir())), 2)

    def test_explains_the_free_limit(self):
        self.assertIn("lite", gemini.explain_error(429))
        self.assertIn("key", gemini.explain_error(403))


if __name__ == "__main__":
    unittest.main()
