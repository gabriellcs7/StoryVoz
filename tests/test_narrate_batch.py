import argparse
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import narrate_batch
from saved_phrases import INDEX, SavedPhrases


class NarrateBatchTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def create(self, name, text="Olá."):
        path = self.folder / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_lists_the_folder_in_order(self):
        for name in ("2-end.txt", "1-start.txt", "photo.png"):
            self.create(name)
        names = [r.name for r in narrate_batch.list_scripts([self.folder])]
        self.assertEqual(names, ["1-start.txt", "2-end.txt"])

    def test_refuses_repeated_names_and_empty_folder(self):
        with self.assertRaisesRegex(ValueError, "no .txt scripts"):
            narrate_batch.list_scripts([self.folder])
        with self.assertRaisesRegex(ValueError, "same name"):
            narrate_batch.list_scripts([self.create("a/x.txt"), self.create("b/x.txt")])

    def test_keeps_what_was_left_halfway(self):
        output = self.folder / "x.mp3"
        self.assertIsNone(narrate_batch.set_aside_partial(output))
        self.create(f"x-partial/{INDEX}", "old")
        self.create(f"x-phrases/{INDEX}", "new")
        partial = narrate_batch.set_aside_partial(output)
        self.assertEqual((partial / INDEX).read_text(), "new")
        self.assertFalse((self.folder / "x-phrases").exists())

    def test_continuing_does_not_send_the_voice_again(self):
        args = argparse.Namespace(voice="My Voice", takes=3, preset=None, libra=None, confirm=True,
                                  language="en", pace=None,
                                  sample=None, sample_text=None, quick=True)
        command = narrate_batch.build_command("r.txt", "r.mp3", args, None)
        self.assertEqual(command[-6:], ["--voice", "My Voice", "--takes", "3", "--language", "en"])
        command = narrate_batch.build_command("r.txt", "r.mp3", args, "r-partial")
        self.assertNotIn("--voice", command)
        self.assertEqual(command[-3:], ["--quick", "--reuse", "r-partial"])

    def test_libra_needs_no_confirmation(self):
        args = argparse.Namespace(voice="default", takes=3, preset=None, libra="omar",
                                  confirm=False, language=None, pace=None, sample=None,
                                  sample_text=None, quick=False)
        command = narrate_batch.build_command("r.txt", "r.mp3", args, None)
        self.assertNotIn("--confirm", command)
        self.assertEqual(command[-2:], ["--libra", "omar"])

    def run_queue(self, result, *extras):
        """Runs the queue with the simulated recorder; `result` receives the command."""
        arguments = ["narrate_batch.py", str(self.folder), "--folder", str(self.folder / "out"),
                     "--confirm", *extras]
        with mock.patch.object(sys, "argv", arguments), \
                mock.patch.object(sys, "stdout"), mock.patch.object(sys, "stderr"), \
                mock.patch("narrate_batch.voicestudio.is_open", return_value=True), \
                mock.patch("narrate_batch.subprocess.run", side_effect=result) as recorder:
            try:
                narrate_batch.main()
            except SystemExit as end:
                return recorder.call_count, end.code
        return recorder.call_count, None

    def test_a_failure_does_not_stop_the_queue_and_only_it_is_redone(self):
        for name in ("a.txt", "b.txt", "c.txt"):
            self.create(name)

        def record(command, fail="b"):
            output = Path(command[command.index("--output") + 1])
            if output.stem != fail:
                output.write_bytes(b"sound")
            return mock.Mock(returncode=0)

        calls, end = self.run_queue(record)
        self.assertEqual(calls, 3)
        self.assertIn("only what is missing", end)
        self.assertEqual(self.run_queue(lambda command: record(command, None)), (1, None))

    def in_two_languages(self, english="[0:00] Hi.\n[0:02] Bye."):
        self.create("en.txt", english)
        self.create("pt.txt", "[0:00] Oi.\n[0:02] Tchau.")
        self.commands = []

        def record(command, fits=True):
            self.commands.append(command)
            output = Path(command[command.index("--output") + 1])
            if output.suffix == ".mp3":
                phrases = SavedPhrases(output.with_name(f"{output.stem}-phrases"), "x", "male", "en")
                lines = narrate_batch.script.read(command[2]).splitlines()
                for number, line in enumerate(lines, 1):
                    phrases.add_phrase(number, line, line, [], 1, 1)
            if fits or output.suffix == ".mp3":
                output.write_bytes(b"x")
            return mock.Mock(returncode=0 if fits else 1)
        return record

    def run_languages(self, record, duration=5.0):
        with mock.patch("narrate_batch.place_on_video.inspect_video",
                        return_value=(duration, True)):
            return self.run_queue(record, "--each-language", "--video", "v.mp4")

    def test_each_language_goes_on_its_own_video(self):
        record = self.in_two_languages()
        self.assertEqual(self.run_languages(record), (4, None))
        languages = [c[c.index("--language") + 1] for c in self.commands if "--language" in c]
        self.assertEqual(languages, ["en", "pt"])
        self.assertTrue((self.folder / "out" / "pt.mp4").exists())
        self.assertEqual(self.run_languages(record), (0, None))

    def test_records_again_only_the_language_whose_text_changed(self):
        record = self.in_two_languages()
        calls, end = self.run_languages(lambda command: record(command, fits=False))
        self.assertEqual((calls, "only what is missing" in end), (4, True))
        self.create("en.txt", "[0:00] Hey.\n[0:02] Bye.")
        self.assertEqual(self.run_languages(record), (3, None))
        self.assertIn("--reuse", self.commands[4])
        self.assertTrue((self.folder / "out" / "en-previous.mp3").exists())

    def test_refuses_translations_that_cannot_work(self):
        long_line = "[0:00] Hi.\n[0:02] " + "This line is far too long for its scene. " * 3
        for english, message in ((long_line, "en.txt, line 2"), ("[0:00] Hi.", "has 2 lines"),
                                 ("Hi.\nBye.", "needs its time")):
            with self.subTest(message):
                calls, end = self.run_languages(self.in_two_languages(english))
                self.assertEqual(calls, 0)
                self.assertIn(message, end)
        self.create("english.txt")
        self.assertIn("name of a language", self.run_languages(None)[1])


if __name__ == "__main__":
    unittest.main()
