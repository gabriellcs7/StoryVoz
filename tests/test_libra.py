import hashlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import libra


class Response(io.BytesIO):
    def __init__(self, contents, status):
        super().__init__(contents)
        self.status = status


class LibraTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        self.data = {"size": 6, "sha256": hashlib.sha256(b"abcdef").hexdigest()}

    def test_four_voices_of_each(self):
        genders = [voice["gender"] for voice in libra.load_voices().values()]
        self.assertEqual((genders.count("male"), genders.count("female")), (4, 4))

    def test_every_voice_has_samples(self):
        for name in libra.load_voices():
            for language in ("pt", "en"):
                self.assertTrue((libra.VOICES / f"{name}-{language}.mp3").is_file())

    def test_resumes_the_download(self):
        (self.folder / "x.bin.partial").write_bytes(b"abc")
        with mock.patch("libra.urllib.request.urlopen", return_value=Response(b"def", 206)) as urlopen:
            libra.download_file("x.bin", self.data, self.folder)
        self.assertEqual(urlopen.call_args[0][0].get_header("Range"), "bytes=3-")
        self.assertEqual((self.folder / "x.bin").read_bytes(), b"abcdef")

    def test_restarts_if_the_server_sends_everything(self):
        (self.folder / "x.bin.partial").write_bytes(b"abc")
        with mock.patch("libra.urllib.request.urlopen", return_value=Response(b"abcdef", 200)):
            libra.download_file("x.bin", self.data, self.folder)
        self.assertEqual((self.folder / "x.bin").read_bytes(), b"abcdef")

    def test_downloads_everything_that_is_missing(self):
        with mock.patch.object(libra, "FILES", {"x.bin": self.data}), \
                mock.patch.object(libra, "FOLDER", self.folder), \
                mock.patch("libra.shutil.disk_usage", return_value=mock.Mock(free=3e9)), \
                mock.patch("libra.urllib.request.urlopen", return_value=Response(b"abcdef", 200)), \
                mock.patch("builtins.print"):
            libra.download()
        self.assertEqual((self.folder / "x.bin").read_bytes(), b"abcdef")

    def test_discards_a_different_file(self):
        with mock.patch("libra.urllib.request.urlopen", return_value=Response(b"change", 200)):
            with self.assertRaisesRegex(ValueError, "different"):
                libra.download_file("x.bin", self.data, self.folder)
        self.assertEqual(list(self.folder.iterdir()), [])

    def test_incomplete_file_counts_as_missing(self):
        with mock.patch.object(libra, "FILES", {"x.bin": self.data}):
            self.assertEqual(libra.missing_files(self.folder), ["x.bin"])
            (self.folder / "x.bin").write_bytes(b"abc")
            self.assertEqual(libra.missing_files(self.folder), ["x.bin"])
            (self.folder / "x.bin").write_bytes(b"abcdef")
            self.assertEqual(libra.missing_files(self.folder), [])


if __name__ == "__main__":
    unittest.main()
