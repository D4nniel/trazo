"""Ask an isolated Codex app server if it sees Trazo's own demo. No model calls."""
import json
import os
from pathlib import Path
import queue
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
from . import __version__
from .skills import demo_spec, skill_files


def probe():
    binary = shutil.which("codex")
    if not binary:
        return {"available":False,"discovered":None,"executed":None}
    with TemporaryDirectory() as d:
        home=Path(d).resolve()
        codex_home=home/".codex"
        codex_home.mkdir()
        (codex_home/"config.toml").write_text("[analytics]\nenabled = false\n")
        cwd=home/"workspace"
        spec=demo_spec()
        folder=cwd/".agents"/"skills"/spec["slug"]
        for filename,data in skill_files(spec).items():
            file=folder/filename
            file.parent.mkdir(exist_ok=True,parents=True)
            file.write_bytes(data)
        env={k:os.environ[k] for k in ("SystemRoot","WINDIR","PATH","PATHEXT","COMSPEC","TMP","TEMP","LANG") if k in os.environ}
        env.update(CODEX_HOME=str(codex_home),HOME=str(home),USERPROFILE=str(home),
                   APPDATA=str(home),LOCALAPPDATA=str(home))
        with subprocess.Popen([binary,"app-server"], cwd=cwd,env=env,stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,encoding="utf-8") as proc:
            messages=queue.Queue()
            def listen():
                for line in proc.stdout:
                    try:
                        messages.put(json.loads(line))
                    except ValueError:
                        pass
                messages.put(None)
            worker=Thread(target=listen,daemon=True)
            worker.start()
            def send(msg):
                proc.stdin.write(json.dumps(msg)+"\n")
                proc.stdin.flush()
                if "id" not in msg:
                    return
                for _ in range(80):
                    response=messages.get(timeout=12)
                    if response is None:
                        raise RuntimeError("No response")
                    if response.get("id")==msg["id"]:
                        return response["result"]
                raise RuntimeError("No response")
            try:
                send({"id":1,"method":"initialize","params":{"clientInfo":{
                    "name":"trazo_probe","title":"Trazo","version":__version__}}})
                send({"method":"initialized","params":{}})
                listing=send({"id":2,"method":"skills/list","params":{"cwds":[str(cwd)],"forceReload":True}})
                skills=[s for item in listing.get("data",[]) for s in item.get("skills",[])
                        if s.get("name")==spec["slug"]]
                detected=any(Path(s.get("path","")).resolve()==(folder/"SKILL.md").resolve()
                             and s.get("enabled",True) for s in skills)
                return {"available":True,"discovered":detected,"executed":None,"passed":detected}
            except (KeyError,queue.Empty,RuntimeError,BrokenPipeError):
                return {"available":True,"discovered":None,"executed":None,"passed":False}
            finally:
                proc.stdin.close()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.terminate()
                    proc.wait(timeout=3)
                worker.join(timeout=2)
