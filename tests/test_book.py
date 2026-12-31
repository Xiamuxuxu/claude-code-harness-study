import json
from pathlib import Path
import subprocess
import sys
import unittest
import xml.etree.ElementTree as xml

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "reader/lessons.json").read_text(encoding="utf-8"))


class Reader(unittest.TestCase):
    def test_exercises(self):
        result = subprocess.run([sys.executable, "run.py", "all"], cwd=ROOT,
                                capture_output=True, encoding="utf-8", check=True, timeout=30)
        self.assertEqual(len(CATALOG), 17)
        for item in CATALOG:
            with self.subTest(module=item["id"]):
                self.assertIn("—— " + item["id"] + " · ", result.stdout)
                self.assertEqual(len(item["steps"]), 4)
                self.assertIn(item["quiz"][3], (0,1))
        self.assertIn("本次新计算 0", result.stdout)

    def test_diagrams(self):
        diagrams = list(ROOT.glob("s??_*/images/*.svg"))
        self.assertEqual(len(diagrams), 26)
        for path in diagrams:
            with self.subTest(name=path.name):
                self.assertIn("images/" + path.name, (path.parents[1] / "README.md").read_text(encoding="utf-8"))
                for element in xml.parse(path).iter():
                    self.assertNotIn("script", element.tag)
                    self.assertFalse(any(k.endswith("href") for k in element.attrib))

    def test_source_references(self):
        for name in ["README.md", "README.en.md"]:
            body = (ROOT / name).read_text(encoding="utf-8")
            for item in CATALOG:
                chapter = next(ROOT.glob(item["id"] + "_*"))
                source = (chapter / "code.py").read_text(encoding="utf-8")
                with self.subTest(index=name, module=chapter.name):
                    self.assertIn(item["entry"], source)
                    self.assertIn(f"({chapter.name}/code.py#L", body)
