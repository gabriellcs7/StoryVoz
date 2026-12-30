import argparse
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import narrate_batch
from saved_phrases import INDEX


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

    def run_queue(self, result):
        """Runs the queue with the simulated recorder; `result` receives the command."""
        arguments = ["narrate_batch.py", str(self.folder), "--folder", str(self.folder / "sai"),
                     "--confirm"]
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


if __name__ == "__main__":
    unittest.main()
