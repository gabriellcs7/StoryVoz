import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from generate_audio import build_request, output_names, seeds


class AudioTest(unittest.TestCase):
    def test_elevenlabs_sends_key_and_model(self):
        request = build_request("Olá", "abc", "fake-key")
        self.assertTrue(request.full_url.startswith("https://api.elevenlabs.io/"))
        self.assertEqual(request.get_header("Xi-api-key"), "fake-key")
        self.assertEqual(json.loads(request.data)["model_id"], "eleven_multilingual_v2")

    def test_voicestudio_stays_local_and_has_no_key(self):
        request = build_request("Olá", "default", "fake-key", "voicestudio")
        self.assertTrue(request.full_url.startswith("http://127.0.0.1:3900/"))
        self.assertIsNone(request.get_header("Xi-api-key"))

    def test_voicestudio_sends_language_and_quality(self):
        body = json.loads(build_request("Olá", "default", tool="voicestudio", seed=7).data)
        self.assertEqual((body["language"], body["num_step"], body["seed"]), ("pt", 32, 7))

    def test_default_voice_uses_the_preferred_settings(self):
        body = json.loads(build_request("Olá", "default", tool="voicestudio").data)
        self.assertEqual(body["instruct"], "female, young adult, moderate pitch")
        self.assertEqual(body["seed"], 2)

    def test_cloned_voice_gets_no_description(self):
        body = json.loads(build_request("Olá", "my-voice", tool="voicestudio").data)
        self.assertNotIn("instruct", body)
        self.assertNotIn("seed", body)

    def test_variations_start_with_the_preferred_one(self):
        self.assertEqual(seeds(3), [2, 1, 3])
        self.assertEqual(output_names("n.mp3", 2), ["n-1.mp3", "n-2.mp3"])
        self.assertEqual(output_names("n.mp3", 1), ["n.mp3"])

    def test_described_voice_replaces_the_preferred_one(self):
        request = build_request("Olá", "default", tool="voicestudio", gender="male",
                                description="female, elderly")
        body = json.loads(request.data)
        self.assertEqual((body["instruct"], body["language"]), ("female, elderly", "pt"))

    def test_voice_name_does_not_change_the_path(self):
        self.assertIn("..%2Fx", build_request("Olá", "../x", "k").full_url)


if __name__ == "__main__":
    unittest.main()
