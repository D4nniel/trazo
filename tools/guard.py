"""Audit the git index, not private files or the developer's environment."""
import argparse
from pathlib import PurePosixPath, Path
import hashlib
import re
import subprocess
import sys
from zipfile import ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
# Source code contains variable names. Match literal assignments and provider
# formats, leaving the stricter free-text filter to the export boundary.
MARKERS=re.compile(
    r"(?i)(?:-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----|"
    r"\b(?:api[_-]?key|secret|token|password|credential|pwd|clave|access[_-]?key|authorization)"
    r"[\x22']?\s*[:=]\s*[\x22'][^\x22'\s]{3,}[\x22']|"
    r"\b(?:AKIA|ASIA)[A-Z0-9]{16}|AIza[A-Za-z0-9_-]{20,}|"
    r"(?:github_pat_|gh[pousr]_|sk[-_]|glpat-|xox[baprs]-)[a-zA-Z0-9_-]{10,}|"
    r"\b(?:bearer|basic)\s+[\w.-]{10,}|eyJ[\w-]{5,}\.[\w-]+\.[\w-]+|"
    r"[a-z]{2,12}://[^\s/]*:[^\s/]+@)"
)
ASSIGNMENT=re.compile(r"(?im)^\s*(?:export[ \t]+)?[A-Z0-9_]*(?:API_?KEY|SECRET|TOKEN|PASSWORD|CLAVE)\s*=\s*[\w+/-]{5,}\s*$")

ROOT=Path(__file__).resolve().parents[1]
DENY_NAME=re.compile(r"(?i)(?:^\.env|private|secret|credentials?|\.npmrc|\.pypirc|~$|id_rsa|\.key|\.pem|\.p12|\.pfx|\.log|\.har)")
ALLOW_PATH=re.compile(r"(?:trazo/(?:web/)?[\w.-]+\.(?:js|css|html|svg|py)|"
                      r"tests/[\w.-]+\.py|tools/[\w.-]+\.py|windows/(?:Controles\.cs|build\.cmd)|"
                      r"skills/trazo-duplex/(?:LICENSE|SKILL\.md|agents/openai\.yaml|scripts/(?:duplex\.py|replay\.py|requirements\.txt))|"
                      r"\.github/(?:workflows/ci\.yml|ISSUE_TEMPLATE/(?:bug\.md|uso\.yml)|dependabot\.yml)|"
                      r"README(?:\.en)?\.md|SECURITY\.md|CONTRIBUTING\.md|CHANGELOG\.md|LICENSE|"
                      r"docs/[\w.-]+\.md|requirements(?:-test)?\.txt|\.gitignore|\.gitattributes|Abrir Trazo\.cmd)")
PERSONAL=re.compile(r"(?i)(?:\b[A-Z]:[\\/]users[\\/][^\\/\s]+|/(?:home|users)/[\w.-]+/|"
                    r"\b[\w.%+-]+@[\w.-]+\.[a-z]{2,}\b)")
OPAQUE=re.compile(r"(?<![\w-])(?=[A-Za-z0-9+/_=-]{32,}(?!\w))(?=[^\s]{0,70}[A-Z])(?=[^\s]{0,70}[a-z])(?=[^\s]{0,70}\d)[A-Za-z0-9+/_=-]{32,}")
RUNNER_LIST="skills/trazo-duplex/scripts/requirements.txt"
# Names, order and exact pins stay fixed here. Versions change in that one file.
RUNNER=re.compile(rb"pypdf==\d[\d.]*\npypdfium2==\d[\d.]*\nPillow==\d[\d.]*\n")
SKILL_PATHS={"SKILL.md","guia.md","teclado.md","scripts/replay.py","scripts/requirements.txt"}


def check(data):
    try:
        source=data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return ["binary"]
    found=[]
    for number,line in enumerate(source.splitlines(),1):
        if (MARKERS.search(line) or PERSONAL.search(line) or ASSIGNMENT.search(line) or
                any(len(set(x))>19 for x in OPAQUE.findall(line)) or "\0" in line):
            found.append(number)
    return found


def index():
    def git(*args):
        return subprocess.check_output(["git",*args],cwd=ROOT,stderr=subprocess.DEVNULL)
    files={}
    for entry in git("ls-files","-s","-z").split(b"\0"):
        if not entry:
            continue
        detail,raw=entry.split(b"\t",1)
        mode,obj,stage=detail.split()
        name=raw.decode("utf-8")
        if mode not in (b"100644",b"100755") or stage!=b"0" or DENY_NAME.search(name) or not ALLOW_PATH.fullmatch(name):
            raise ValueError("Archivo fuera de la lista permitida. Revisa el índice local.")
        if int(git("cat-file","-s",obj.decode()))>512000:
            raise ValueError("Archivo demasiado grande.")
        files[name]=git("cat-file","blob",obj.decode())
    folder="skills/trazo-duplex/"
    required={"LICENSE","SKILL.md","agents/openai.yaml","scripts/duplex.py","scripts/replay.py","scripts/requirements.txt"}
    if {n[len(folder):] for n in files if n.startswith(folder)}!=required:
        raise ValueError("Revisa los archivos de la habilidad.")
    if (files[folder+"LICENSE"]!=files["LICENSE"] or
            files[folder+"scripts/replay.py"]!=files["trazo/replay.py"] or
            not RUNNER.fullmatch(files[RUNNER_LIST]) or
            files["requirements.txt"].splitlines()[0]!=b"-r "+RUNNER_LIST.encode()):
        raise ValueError("Revisa la copia portátil de la habilidad.")
    return files


def skill_zip(path):
    files={}
    with ZipFile(path) as z:
        if len(z.infolist()) not in (3,5,6):
            raise ValueError("Unexpected manifest")
        folder=None
        for item in z.infolist():
            dirs=PurePosixPath(item.filename).parts
            if (len(dirs)<2 or not re.fullmatch(r"[a-z0-9-]{1,64}",dirs[0])
                    or "/".join(dirs)!=item.filename or (folder and folder!=dirs[0])):
                raise ValueError("Invalid path")
            folder=dirs[0]
            filename="/".join(dirs[1:])
            if filename not in SKILL_PATHS|{"layout.json"} or filename in files or item.file_size>512000 or item.extra or item.comment:
                raise ValueError("Unexpected archive entry")
            files[filename]=z.read(item)
            if filename=="scripts/replay.py" and files[filename]!=(ROOT/"trazo"/"replay.py").read_bytes():
                raise ValueError("Unknown runner")
        if "scripts/requirements.txt" in files:
            pins=(ROOT/RUNNER_LIST).read_bytes().replace(b"\r\n",b"\n")
            if not RUNNER.fullmatch(pins) or files["scripts/requirements.txt"]!=pins:
                raise ValueError("Unexpected dependency list")
        if "layout.json" in files:
            import json
            from trazo.replay import layout_order
            layout=json.loads(files["layout.json"])
            layout_order(layout,layout.get("counts") or [1]*len(layout["turns"]))
        if set(files) not in (SKILL_PATHS,SKILL_PATHS|{"layout.json"},{"SKILL.md","guia.md","teclado.md"}) or z.comment:
            raise ValueError("Unexpected files")
    return files


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--skill", type=Path)
    parser.add_argument("--bundle",type=Path)
    args=parser.parse_args()
    try:
        files=skill_zip(args.skill) if args.skill else index()
        if not files:
            raise ValueError("Empty")
        failures=0
        for name,data in files.items():
            issues=check(data)
            if issues:
                failures+=1
                print("REVIEW",name,"lines",issues)
        if failures:
            sys.exit(1)
        print("PASS",len(files),"text files checked")
        if args.bundle and not args.skill:
            with ZipFile(args.bundle,"x",compression=8) as z:
                for name,data in files.items():
                    z.writestr("trazo/"+name,data)
            print("SHA-256",hashlib.sha256(args.bundle.read_bytes()).hexdigest())
    except Exception:
        sys.exit("Blocked. Check file list and formats. No contents printed.")
