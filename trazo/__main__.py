import argparse
import json
from pathlib import Path
from . import __version__
from .replay import replay, save_new, read_layout
from .skills import demo_spec, skill_files, verify
from .incident import trial, report
from .examples import stacks


def demo(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    spec = demo_spec()
    for rel, data in skill_files(spec).items():
        p = folder/spec["slug"]/rel
        p.parent.mkdir(exist_ok=True, parents=True)
        save_new(p, data)
    for n, missing, name in [(2, False, "4"), (3, False, "6"), (3, True, "incompleto")]:
        dest = folder/name
        dest.mkdir()
        for kind, data in zip(("anversos","reversos"), stacks(n,missing)):
            save_new(dest/(kind+".pdf"), data)
        if not missing:
            check = replay(dest/"anversos.pdf", dest/"reversos.pdf", dest/"copia.pdf")
            save_new(dest/"verificacion.json", json.dumps(check,indent=2).encode())
    layout = dict(schema="trazo-pdf/1", mode="positions", counts=[2,2],
                  order=[[1,1,180],[1,0,180],[0,0,0]])
    save_new(folder/"seleccion.json", json.dumps(layout, indent=2).encode())
    save_new(folder/"incidencia.md", report().encode("utf-8"))
    return verify(folder/spec['slug'])


def main():
    parser = argparse.ArgumentParser(prog="python -m trazo")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="op", required=True)
    web = sub.add_parser("studio")
    web.add_argument("--port", type=int, default=0)
    web.add_argument("--no-browser", action="store_true")
    sub.add_parser("demo").add_argument("folder")
    sub.add_parser("check").add_argument("folder")
    sub.add_parser("probe-codex")
    for op in ("issue", "reproduce"):
        p = sub.add_parser(op)
        p.add_argument("--missing", action="store_true")
        if op == "reproduce":
            p.add_argument("--bug", action="store_true")
    r = sub.add_parser("replay")
    r.add_argument("front")
    r.add_argument("back",nargs="?")
    r.add_argument("output")
    opts=r.add_mutually_exclusive_group()
    opts.add_argument("--direct", action="store_true")
    opts.add_argument("--layout",type=Path)
    from .extras import add_commands, command
    add_commands(sub)
    args = parser.parse_args()
    if args.op == "studio":
        from .server import serve
        return serve(args.port, not args.no_browser)
    if args.op == "demo":
        result = demo(args.folder)
    elif args.op == "check":
        result = verify(args.folder)
    elif args.op == "probe-codex":
        from .probe import probe
        result = probe()
    elif args.op == "issue":
        print(report(args.missing))
        return
    elif args.op == "reproduce":
        result = trial(missing=args.missing, bug=args.bug)
    elif args.op == "replay":
        try:
            layout = read_layout(args.layout) if args.layout else None
            if args.layout and layout is None:
                raise ValueError("Revisa la plantilla.")
            result = replay(args.front, args.back, args.output, not args.direct, layout)
        except Exception as exc:
            error = "Revisa los PDF, la plantilla y los permisos."
            if isinstance(exc, FileExistsError):
                error = "La salida ya existe. Elige una ruta nueva."
            elif type(exc) is ValueError and str(exc).startswith(("Pilas incompatibles (","Los tamaños no coinciden")):
                error = str(exc)
            parser.exit(2, f"Revisión necesaria. {error}\n")
    else:
        result = command(args)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if result.get("formato") is False or result.get("passed") is False or result.get("entorno") == "sistema incompatible":
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        main()
    except FileExistsError:
        raise SystemExit("La salida ya existe. Elige un nombre nuevo.") from None
    except Exception as exc:
        safe="Revisa archivos, tamaños y permisos. Ningún detalle del documento se mostrará aquí."
        if type(exc) is ValueError and str(exc).startswith(("Pilas incompatibles (","Confirma el SHA-256",
                "Usa un documento", "Revisa los marcadores", "No hay separadores", "Falta index.html")):
            safe=str(exc)
        raise SystemExit(f"Revisión necesaria. {safe}") from None
