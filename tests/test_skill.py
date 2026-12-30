import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDES = [ROOT / "SKILL.md", *sorted((ROOT / "references").rglob("*.md"))]


class SkillTest(unittest.TestCase):
    """What AIs require to accept the skill: https://agentskills.io/specification"""

    def test_front_matter_follows_the_open_standard(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        header = re.match(r"---\n(.*?)\n---\n", text, re.S).group(1)
        fields = dict(line.split(": ", 1) for line in header.splitlines())
        self.assertEqual(set(fields), {"name", "description"})
        self.assertRegex(fields["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(fields["description"]), 1024)
        # A colon in the middle breaks the YAML; some AIs refuse "<" and ">".
        self.assertNotRegex(fields["description"], r": |[<>]")

    def test_guide_links_exist(self):
        for guide in GUIDES + [ROOT / "README.md", ROOT / "INSTALL.md", ROOT / "voices/README.md"]:
            for destination in re.findall(r"\]\((?!http)([^)#]+)", guide.read_text(encoding="utf-8")):
                self.assertTrue((guide.parent / destination).exists(), f"{guide.name}: {destination}")

    def test_mentioned_commands_exist(self):
        scripts = {a.name: a.read_text(encoding="utf-8") for a in (ROOT / "scripts").glob("*.py")}
        options = set(re.findall(r'"(--[a-z-]+)"', "\n".join(scripts.values())))
        for guide in GUIDES + [ROOT / "README.md", *(ROOT / "examples").glob("*.md")]:
            text = guide.read_text(encoding="utf-8")
            with self.subTest(guide.name):
                self.assertLessEqual(set(re.findall(r"scripts/(\w+\.py)", text)), set(scripts))
                cited = set(re.findall(r"(?<![\w-])--[a-z]+(?:-[a-z]+)*", text))
                self.assertLessEqual(cited, options)

    def test_instructions_work_for_any_ai(self):
        for file in GUIDES + sorted((ROOT / "scripts").glob("*.py")):
            self.assertNotIn("claude", file.read_text(encoding="utf-8").lower(), file.name)


if __name__ == "__main__":
    unittest.main()
