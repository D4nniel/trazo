"""Check the skill as a separate installation with synthetic page identifiers."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from trazo.examples import example
from trazo.replay import read_pdf
from trazo.skills import verify

SKILL = Path(__file__).resolve().parents[1] / "skills" / "trazo-duplex"


class Duplex(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.copy = self.root / "installed" / SKILL.name
        shutil.copytree(SKILL, self.copy)
        self.a = self.root / "prueba A.pdf"
        self.b = self.root / "prueba B.pdf"
        self.output = self.root / "resultado.pdf"
        self.a.write_bytes(example([1, 3, 5], address=None))
        self.b.write_bytes(example([6, 4, 2], address=None))
        self.layout = self.root / "layout.json"

    def call(self, *args, fail=False):
        p = subprocess.run([sys.executable, "-I", "-B", self.copy / "scripts/duplex.py", *args],
                           cwd=self.root, capture_output=True, timeout=45)
        self.assertEqual(p.returncode, 2 if fail else 0)
        self.assertFalse(p.stdout if fail else p.stderr)
        result = p.stderr if fail else p.stdout
        for piece in (b"prueba", b"resultado.pdf", b"layout.json", b"Cuaderno", b"Traceback"):
            self.assertNotIn(piece, result)
        return json.loads(result)

    def test_standalone_self_test(self):
        self.assertTrue(verify(self.copy)["formato"])
        result = self.call("--self-test")
        self.assertEqual(result["sequence"], list(range(1, 7)))
        self.assertEqual(result["missing_side"], "blocked")
        self.assertEqual(result["overwrite"], "blocked")

    def test_preview_requires_explicit_order_to_write(self):
        info = self.call(self.a, self.b)
        self.assertEqual(info["status"], "preview")
        self.assertEqual(info["examples"], {"direct": [[1, 1], [2, 2], [3, 3]],
                                            "reverse": [[1, 3], [2, 2], [3, 1]]})
        self.assertEqual(self.call(self.a, self.b, "--out", self.output, fail=True)["reason"],
                         "order_required")
        self.assertEqual(set(self.root.glob("*.pdf")), {self.a, self.b})

    def test_replay_order_rotation_and_inputs(self):
        for order in ("direct", "reverse"):
            self.b.write_bytes(example([2, 4, 6] if order == "direct" else [6, 4, 2], address=None))
            self.layout.write_text(json.dumps(dict(schema="trazo-pdf/1", mode=order, turns=[0, 180])),
                                   encoding="utf-8")
            args = (["--layout", self.layout] if order == "reverse" else
                    ["--order", "direct", "--turn-backs", "180"])
            before = [p.read_bytes() for p in (self.a, self.b, self.layout)]
            out = self.root / (order + ".pdf")
            result = self.call(self.a, self.b, *args, "--out", out)
            self.assertEqual(result["checked"], 6)
            self.assertEqual(result["clockwise"], [0, 180])
            copy = out.read_bytes()
            pages = read_pdf(copy).pages
            self.assertEqual([p.rotation for p in pages], [0, 180]*3)
            self.assertEqual([int(t) for p in pages for t in p.extract_text().splitlines()
                              if t.isdigit()], list(range(1, 7)))
            self.assertEqual(self.call(self.a, self.b, *args, "--out", out, fail=True)["reason"],
                             "destination_exists")
            self.assertEqual(out.read_bytes(), copy)
            self.assertEqual([p.read_bytes() for p in (self.a, self.b, self.layout)], before)

    def test_reject_mismatch_conflict_and_wrong_template(self):
        flags = ["--out", self.output]
        self.layout.write_text(json.dumps(dict(schema="trazo-pdf/1", mode="append", turns=[0, 0])),
                               encoding="utf-8")
        for args in ([self.a, self.b, "--layout", self.layout],
                     [self.a, self.b, "--layout", self.layout, "--order", "direct"],
                     [self.a, self.a, "--order", "direct"],
                     [self.a, self.b, "--order", "reverse", "--turn-backs", "45"]):
            self.assertEqual(self.call(*args, *flags, fail=True)["status"], "stopped")
            self.assertFalse(self.output.exists())
        self.b.write_bytes(example([2, 4], address=None))
        result = self.call(self.a, self.b, "--order", "reverse", *flags, fail=True)
        self.assertEqual(result["reason"], "unequal_stacks")
        self.assertFalse(self.output.exists())
