"""One reviewed dependency list. A second copy once held back a security update."""
from base64 import a85encode
from io import BytesIO
from pathlib import Path
import re
import struct
import unittest

import pypdf
from pypdf.errors import PyPdfError
from trazo.replay import read_pdf
from trazo.skills import demo_spec, skill_files

ROOT = Path(__file__).resolve().parents[1]
LIST = "skills/trazo-duplex/scripts/requirements.txt"


def object_stream(padding=b""):
    """A one-page PDF whose page tree sits in an ASCII85 object stream."""
    head = body = b""
    for n, item in enumerate([b"<</Type/Catalog/Pages 2 0 R>>",
                              b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
                              b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 200]>>"], 1):
        head += b"%d %d " % (n, len(body))
        body += item + b" "
    raw = a85encode(head + body + padding) + b"~>"
    out = BytesIO()
    out.write(b"%PDF-1.7\n")
    start = out.tell()
    out.write(b"4 0 obj\n<</Type/ObjStm/N 3/First %d/Filter/ASCII85Decode/Length %d>>\nstream\n"
              % (len(head), len(raw)) + raw + b"\nendstream\nendobj\n")
    table = out.tell()
    rows = [(0, 0, 65535), *((2, 4, i) for i in range(3)), (1, start, 0), (1, table, 0)]
    data = b"".join(struct.pack(">BIH", *row) for row in rows)
    out.write(b"5 0 obj\n<</Type/XRef/Size 6/Root 1 0 R/W[1 4 2]/Length %d>>\nstream\n" % len(data)
              + data + b"\nendstream\nendobj\nstartxref\n%d\n%%%%EOF\n" % table)
    return out.getvalue()


class Pins(unittest.TestCase):
    def test_every_export_reads_one_list(self):
        pins = (ROOT / LIST).read_text("utf-8").splitlines()
        self.assertEqual([p.partition("==")[0] for p in pins], ["pypdf", "pypdfium2", "Pillow"])
        exported = skill_files(demo_spec())["scripts/requirements.txt"]
        self.assertEqual(exported.decode().splitlines(), pins)
        first, *others = (ROOT / "requirements.txt").read_text("utf-8").splitlines()
        self.assertEqual(first, "-r " + LIST)
        self.assertFalse([x for x in others if re.match(r"(?i)(?:pypdf|pypdfium2|pillow)\b", x)])
        for folder in ("trazo", "tools"):
            for source in (ROOT / folder).glob("*.py"):
                self.assertNotRegex(source.read_text("utf-8"), r"(?i)(?:pypdf|pypdfium2|pillow)==\d", source.name)

    def test_opening_a_crafted_pdf_stays_within_the_limit(self):
        """GHSA-rvrg-hgq3-7xhv and GHSA-rv89-cpj4-746j, checked with a few kilobytes."""
        self.assertLessEqual(pypdf.get_configuration().ascii85_maximum_output_length, 75_000_000)
        self.assertEqual(len(read_pdf(object_stream()).pages), 1)
        crafted = object_stream(bytes(40_000))
        self.assertLess(len(crafted), 12_000)
        with pypdf.apply_configuration(ascii85_maximum_output_length=20_000):
            with self.assertRaises(PyPdfError):
                read_pdf(crafted)


if __name__ == "__main__":
    unittest.main()
