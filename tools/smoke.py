"""Only trusted commands are run here, never commands parsed from user documents."""
from tempfile import TemporaryDirectory
from pathlib import Path
import subprocess
import sys
import os

root=Path(__file__).resolve().parents[1]
with TemporaryDirectory() as d:
    binary=sys.executable
    env={k:v for k,v in os.environ.items() if k in
         {"SYSTEMROOT","WINDIR","PATH","PATHEXT","TEMP","TMP","COMSPEC","LANG"}}
    env.update(PYTHONPATH=str(root),PYTHONUTF8="1")
    def run(*args, expected=0):
        x=subprocess.run([binary,"-m","trazo",*args],cwd=d,env=env,timeout=50,
                         stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        if x.returncode!=expected:
            raise SystemExit("FAIL "+args[0])
    run("demo","ejemplos")
    run("check","ejemplos/intercalar-escaneos")
    run("replay","ejemplos/6/anversos.pdf","ejemplos/6/reversos.pdf","copia.pdf")
    run("compare","copia.pdf","ejemplos/6/copia.pdf")
    run("replay","ejemplos/incompleto/anversos.pdf","ejemplos/incompleto/reversos.pdf","falta.pdf",expected=2)
    for size, expected in [(4, 0), (6, 2)]:
        run("replay",f"ejemplos/{size}/anversos.pdf",f"ejemplos/{size}/reversos.pdf",f"seleccion-{size}.pdf",
            "--layout","ejemplos/seleccion.json",expected=expected)
    assert (Path(d)/"seleccion-4.pdf").is_file()
    assert all(not (Path(d)/name).exists() for name in ("falta.pdf", "seleccion-6.pdf"))
    run("reproduce","--bug",expected=1)
    run("reproduce")
    run("reproduce","--missing","--bug",expected=1)
    run("reproduce","--missing")
print("PASS clean example, CLI replay, comparison and regression checks")
