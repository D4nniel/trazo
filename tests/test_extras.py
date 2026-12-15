from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import wave
from zipfile import ZipFile
from pypdf import PdfWriter
from reportlab.pdfgen.canvas import Canvas
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
from trazo.documents import compare,fields,read_pdf,split_plan,split_zip
from trazo.examples import example
from trazo.maintain import docs
from trazo.replay import compose
from trazo.series import sonify


def fake_form(names):
    stream=BytesIO()
    canvas=Canvas(stream)
    for i,name in enumerate(names):
        canvas.acroForm.textfield(name=name, value="FICTICIO", x=20,y=30+i*50)
    canvas.showPage()
    canvas.save()
    return stream.getvalue()


def sample_patch():
    buf=BytesIO()
    c=Canvas(buf,pagesize=(600,800))
    for item in ("QR","T","A","B","T","C","II"):
        if item in ("T","II"):
            y=750
            for h in ([6,15,6,15] if item=="T" else [15,6,6,15]):
                y-=h
                c.rect(40,y,520,h,fill=1,stroke=0)
                y-=6
        elif item=="QR":
            qr=QrCodeWidget("ordinary QR")
            drawing=Drawing(120,120)
            drawing.add(qr)
            renderPDF.draw(drawing,c,50,660)
        else:
            c.drawString(35,700,item)
        c.showPage()
    c.save()
    return buf.getvalue()


class Documents(unittest.TestCase):
    def test_split_six(self):
        data=example(range(1,7),marks=["Índice","ÍNDICE","Mapa/Sur","Mapa:Sur","NUL",".."])
        plan=split_plan(data,"bookmarks")
        names=[part["file"] for part in plan["parts"]]
        self.assertEqual(len(set(x.casefold() for x in names)),6)
        self.assertEqual(names[0],"Índice.pdf")
        self.assertIn("_NUL.pdf",names)
        self.assertFalse(any("/" in x or ":" in x for x in names))
        with ZipFile(BytesIO(split_zip(data,plan))) as z:
            self.assertEqual(z.namelist(),names)
            for n,name in enumerate(names,1):
                pages=read_pdf(z.read(name)).pages
                self.assertEqual(len(pages),1)
                self.assertIn(f"{n:02}",pages[0].extract_text().splitlines())
        with self.assertRaises(ValueError):
            split_plan(example([1]),"bookmarks")

    def test_patch_excludes_qr_and_ii(self):
        data=sample_patch()
        plan=split_plan(data,"patch")
        self.assertEqual(plan["excluded"],[2,5])
        self.assertEqual([(r["start"],r["end"]) for r in plan["parts"]],[(1,1),(3,4),(6,7)])
        with ZipFile(BytesIO(split_zip(data,plan))) as z:
            self.assertEqual([len(read_pdf(z.read(n)).pages) for n in z.namelist()],[1,2,2])

    def test_compare(self):
        original=example([1,2],marks=["Uno","Dos"])
        w=PdfWriter(clone_from=BytesIO(original))
        w.add_metadata({"/ModDate":"D:20000201040000"})
        dest=BytesIO();w.write(dest)
        self.assertTrue(compare(original,dest.getvalue())["passed"])
        data,_=compose([original],[[0,0,0],[0,1,90]])
        self.assertIn("rotation",compare(original,data)["pages"][0]["changes"])
        diff=compare(original,example([1,3],marks=["Uno","Tres"],address=None))
        self.assertTrue(diff["bookmarks_changed"])
        self.assertIn("links",diff["pages"][0]["changes"])
        self.assertIn("text",diff["pages"][1]["changes"])

    def test_form_does_not_disclose_values(self):
        a=fake_form(["apellido","pais","extra","hotel"])
        b=fake_form(["apellidos","pais_1","hotel"])
        change=fields(a,b)
        self.assertEqual(change["removed"],["apellido","extra","pais"])
        self.assertEqual(change["review"]["extra"],[])
        self.assertEqual(change["review"]["pais"][0],"pais_1")
        self.assertNotIn("FICTICIO",str(change))
        with self.assertRaises(ValueError):
            compose([a],[[0,0,0]])

    def test_docs_by_section(self):
        with TemporaryDirectory() as d:
            first,second=[Path(d)/p for p in ("one.md","two.md")]
            plan="<!-- check: setup -->\n```sh\npython -m pip install -r demo.txt\n```\n<!-- check: test -->\n[test](one.md)\n"
            first.write_text(plan)
            second.write_text(plan.replace("demo","gone"))
            (Path(d)/"demo.txt").touch()
            self.assertTrue(docs(first)["passed"])
            result=docs(first,second)
            self.assertEqual(result["different"],["setup"])
            self.assertEqual(result["translation_broken"][0]["line"],3)
            second.write_text(plan.replace("one.md","missing.md"))
            self.assertEqual(docs(first,second)["different"],["test"])

    def test_csv(self):
        audio,rows=sonify("k,valor\na,0\nb,\nc,4\nd,4\n","valor")
        self.assertEqual([r["kind"] for r in rows],["cero","vacío","valor","valor"])
        self.assertTrue(rows[-1]["tie"])
        with wave.open(BytesIO(audio),"rb") as wav:
            chunks=[wav.readframes(8820) for _ in range(4)]
            self.assertGreater(max(chunks[0]),0)
            self.assertEqual(max(chunks[1]),0)
            self.assertNotEqual(chunks[2],chunks[3])
        for bad in ["NaN","inf","abc"]:
            with self.assertRaises(ValueError):
                sonify("val\n"+bad+"\n","val")
