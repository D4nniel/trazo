"""Go from the actual browser download to fresh input files."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from tools.guard import skill_zip,check
from trazo.examples import stacks
from trazo.replay import read_pdf
from .browser import OUT


def test():
    files=skill_zip(OUT/"skill.zip")
    assert not any(check(x) for x in files.values())
    assert b"{{anversos}}" in files["SKILL.md"]
    assert b"{{reversos}}" in files["SKILL.md"]
    assert b"{{salida}}" in files["SKILL.md"]
    with TemporaryDirectory() as temp:
        root=Path(temp).resolve()
        for name,data in files.items():
            p=root/name
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(data)
        trials=[]
        for size,missing in [(3,False),(4,False),(3,True)]:
            src=stacks(size,missing)
            paths=[root/"Frentes A.pdf",root/"Vueltas B.pdf"]
            for file,data in zip(paths,src):
                file.write_bytes(data)
            out=root/f"combinado-{size}-{missing}.pdf"
            cmd=[sys.executable,"scripts/replay.py",*paths,out]
            result=subprocess.run(cmd,cwd=root,capture_output=True,timeout=30)
            assert result.returncode == (2 if missing else 0)
            assert all(f.read_bytes()==data for f,data in zip(paths,src))
            assert missing != out.exists()
            order=[]
            if not missing:
                pdf=read_pdf(out.read_bytes())
                order=[int(l) for page in pdf.pages for l in page.extract_text().splitlines() if l.strip().isdigit()]
                assert order==list(range(1,size*2+1))
                unchanged=hashlib.sha256(out.read_bytes()).digest()
                retry=subprocess.run(cmd,cwd=root,capture_output=True,timeout=30)
                assert retry.returncode==2 and hashlib.sha256(out.read_bytes()).digest()==unchanged
            trials.append({"front":size,"back":size-int(missing),"pages":order,
                           "inputs_unchanged":True,"exit_code":result.returncode})
        print("PASS browser ZIP to isolated inputs",trials)
        (OUT/"repeticion.json").write_text(json.dumps(trials,indent=2),encoding="utf-8")


if __name__=="__main__":
    test()
