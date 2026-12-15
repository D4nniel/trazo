from base64 import b64encode, b64decode
from pathlib import Path
from .documents import split_plan, split_zip, fields, compare
from .series import sonify
from .replay import save_new
from .maintain import docs, offline


def add_commands(sub):
    for name in ("compare","fields","docs","parity","split","sound","offline"):
        p = sub.add_parser(name)
        p.add_argument("first",type=Path)
        if name in ("compare","fields","parity"):
            p.add_argument("second",type=Path)
        if name in ("sound","split"):
            p.add_argument("--out", type=Path, required=name=="sound")
        if name == "sound":
            p.add_argument("--column",required=True)
        if name == "split":
            p.add_argument("--mode",choices=["bookmarks","patch"], default="bookmarks")
            p.add_argument("--confirm", help="SHA-256 del archivo que se revisó.")
        if name == "offline":
            p.add_argument("steps",nargs="+", help="click=selector, see=selector, text=texto o key=tecla")


def command(args):
    op = args.op
    if op=="offline":
        return offline(args.first,args.steps)
    if op in ("docs","parity"):
        return docs(args.first,getattr(args,"second",None))
    if op=="sound":
        data,events = sonify(args.first.read_text("utf-8-sig"),args.column)
        save_new(args.out,data)
        return dict(events=events)
    raw = args.first.read_bytes()
    if op=="split":
        from hashlib import sha256
        plan = split_plan(raw, args.mode)
        plan["sha256"] = sha256(raw).hexdigest()
        if args.out:
            if args.confirm != plan["sha256"]:
                raise ValueError("Confirma el SHA-256 de la vista previa con --confirm.")
            save_new(args.out,split_zip(raw,plan))
        return plan
    return (compare if op=="compare" else fields)(raw,args.second.read_bytes())


def api(args):
    op = args["tool"]
    if op=="sound":
        data,events = sonify(args["csv"],args["column"])
        return {"events":events,"file":b64encode(data).decode()}
    raw = [b64decode(x,validate=True) for x in args["files"]]
    if op in ("patch","bookmarks"):
        plan = split_plan(raw[0],op)
        result = dict(plan=plan)
        if args.get("confirm")==plan:
            result["file"]=b64encode(split_zip(raw[0],plan)).decode()
        return result
    if op in ("compare","fields"):
        return (compare if op=="compare" else fields)(*raw)
    raise ValueError("Revisa la herramienta elegida.")
