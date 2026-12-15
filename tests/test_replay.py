import json
import tempfile
import unittest
from pathlib import Path
import subprocess
import sys
from trazo.examples import example, stacks
from trazo.replay import compose, interleave, read_pdf, replay, links
from trazo.replay import layout_order, read_layout
from trazo.skills import demo_spec, skill_files, verify, draft
from trazo.incident import trial


class Workflow(unittest.TestCase):
    def test_4_to_6_and_stop(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            spec = demo_spec()
            skill = root/spec['slug']
            for filename, data in skill_files(spec).items():
                f = skill/filename
                f.parent.mkdir(exist_ok=True, parents=True)
                f.write_bytes(data)
            self.assertTrue(verify(skill)['formato'])
            for size, missing in [(2, False), (3, False), (3, True)]:
                src = stacks(size, missing)
                paths = [root/f"in{i}.pdf" for i in range(2)]
                for f, raw in zip(paths, src):
                    f.write_bytes(raw)
                out = root/f"out-{size}-{missing}.pdf"
                run = subprocess.run([sys.executable, skill/"scripts/replay.py", *paths, out],
                                     capture_output=True)
                self.assertEqual([f.read_bytes() for f in paths], src)
                if missing:
                    self.assertNotEqual(run.returncode, 0)
                    self.assertFalse(out.exists())
                else:
                    self.assertEqual(run.returncode, 0, run.stderr)
                    numbers = [int(line.strip()) for p in read_pdf(out.read_bytes()).pages
                               for line in p.extract_text().splitlines() if line.strip().isdigit()]
                    self.assertEqual(numbers, list(range(1, 2*size+1)))
                    with self.assertRaises(FileExistsError):
                        replay(*paths, out)

    def test_reorder_internal(self):
        raw = example([1,2,3], internal=True)
        result, audit = compose([raw], [[0,2,270],[0,0,90],[0,1,180]])
        doc = read_pdf(result)
        self.assertIn(("page",0), links(doc,1))
        self.assertEqual([x.rotation for x in doc.pages], [270,90,180])
        self.assertEqual(audit["pages"][1]["links"], 2)
        with self.assertRaises(ValueError):
            compose([raw], [[0,0,0]])

    def test_invalid_and_direct(self):
        self.assertEqual(interleave(2,2,False)[1],(1,0,0))
        for order in ([], [[0,2,0]], [[0,0,30]], [[0,0,0]]*2):
            with self.assertRaises(ValueError):
                compose([example([1])], order)

    def test_reusable_layouts(self):
        template = dict(schema="trazo-pdf/1", mode="reverse", turns=[0, 180])
        self.assertEqual(layout_order(template, [2,2]),
                         [[0,0,0],[1,1,180],[0,1,0],[1,0,180]])
        self.assertEqual(layout_order(template, [3,3])[1], [1,2,180])
        self.assertEqual(layout_order(dict(template, mode="direct"), [3,3])[1], [1,0,180])
        self.assertEqual(layout_order(dict(template, mode="append"), [1,2]),
                         [[0,0,0],[1,0,180],[1,1,180]])
        for record, sizes in [(template, [2,1]), (template,[126,126]),
                              (dict(template, turns=[False,90]),[1,1]),
                              (dict(template, extra=1),[1,1]), (template,[True,1])]:
            with self.assertRaises(ValueError):
                layout_order(record, sizes)

    def test_positions_and_single_input(self):
        template = dict(schema="trazo-pdf/1", mode="positions", counts=[3],
                        order=[[0,2,270],[0,0,90]])
        spec = dict(demo_spec(), layout=template, counts=[3], result=template["order"],
                    steps=[dict(code="range", text="Conservar la tercera y la primera.")])
        data = skill_files(spec)
        self.assertEqual(json.loads(data["layout.json"]),template)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            source, out = root/"original.pdf", root/"copia.pdf"
            raw = example([8, 9, 10])
            source.write_bytes(raw)
            for name, body in data.items():
                (root/name).parent.mkdir(exist_ok=True)
                (root/name).write_bytes(body)
            cmd=[sys.executable,"scripts/replay.py",source,out,"--layout","layout.json"]
            run=subprocess.run(cmd,cwd=root,capture_output=True)
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(source.read_bytes(),raw)
            doc=read_pdf(out.read_bytes())
            self.assertEqual([p.rotation for p in doc.pages],[270,90])
            self.assertEqual([int(s) for p in doc.pages for s in p.extract_text().splitlines()
                              if s.strip().isdigit()], [10,8])
            source.write_bytes(example([10,11]))
            other=root/"other.pdf"
            cmd[3]=other
            self.assertEqual(subprocess.run(cmd,cwd=root,capture_output=True).returncode,2)
            self.assertFalse(other.exists())
            bad=root/"bad.json"
            bad.write_text('{"mode":"append","mode":"direct"}')
            with self.assertRaises(ValueError):
                read_layout(bad)
        for order in ([], [[0,1,0],[0,1,90]], [[0,0,True]], [[0,3,0]], [[1,0,0]]):
            with self.assertRaises(ValueError):
                layout_order(dict(template,order=order), [3])
        with self.assertRaises(ValueError):
            skill_files(dict(spec,result=[[0,0,0]]))
        with self.assertRaises(ValueError):
            skill_files(dict(spec,steps=[dict(code="note",text="Revisar.")]))
        with self.assertRaises(ValueError):
            skill_files(dict(spec,reviewed="false"))

    def test_draft_is_text_only(self):
        text = {"text":"Usar [Guardar]", "key":"Tab"}
        safe = {"schema":"trazo-notes/1", "steps":[text, {"text":"", "key":""}]}
        self.assertEqual(draft(draft(safe)), safe)
        for steps in ([], [text]*201, [dict(text, clip=1)], [dict(text, text="archivo.pdf")],
                      [dict(text, key="correo"+"@ejemplo.test")], [dict(text, key=1)]):
            with self.assertRaises(ValueError):
                draft(dict(safe, steps=steps))
        with self.assertRaises(ValueError):
            draft(dict(safe, reviewed=True))

    def test_reference(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/".agents/skills/ejemplo"
            p.mkdir(parents=True)
            (p/"SKILL.md").write_text("---\nname: ejemplo\ndescription: test\ncompatibility: "
                + ("Linux" if sys.platform == "win32" else "Windows")+"\n---\n[archivo](roto.py)")
            report = verify(p)
            self.assertFalse(report['formato'])
            self.assertTrue(report['clientes']['Codex']['ubicacion'])
            self.assertEqual(report['entorno'], 'sistema incompatible')
            self.assertEqual(report['clientes']['Codex']['deteccion'], 'sin verificar')

    def test_manual_private(self):
        spec = demo_spec()
        spec["recipe"] = False
        self.assertNotIn("scripts/replay.py", skill_files(spec))
        for x in ["a"+"@b.test", "d:/privado", "https://example.org", "factura.pdf"]:
            with self.assertRaises(ValueError):
                skill_files(dict(spec,goal=x))
        spec["steps"][0]["pending"] = True
        with self.assertRaises(ValueError):
            skill_files(spec)

    def test_incident(self):
        for missing in (False, True):
            self.assertFalse(trial(missing=missing,bug=True)["passed"])
            self.assertTrue(trial(missing=missing)["passed"])
