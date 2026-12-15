"""Read-only documentation checks and a local browser probe."""
from pathlib import Path
import re
import shlex
from urllib.parse import unquote, urlsplit
import mimetypes


def review_readme(path):
    p = Path(path).resolve()
    root = p.parent
    sections = {"intro":[]}
    heading = "intro"
    issues = []
    fence = False
    for n,line in enumerate(p.read_text("utf-8-sig").splitlines(),1):
        if line.startswith(chr(96)*3):
            fence = not fence
            continue
        if not fence:
            marker = re.fullmatch(r"<!-- check: ([a-z0-9_-]+) -->",line)
            if marker:
                heading = marker[1]
                sections.setdefault(heading, [])
            for ref in re.findall(r"\]\(([^)\s]+)",line):
                parts = urlsplit(ref)
                sections[heading].append(("link",ref))
                if parts.scheme or not parts.path:
                    continue
                target = (root/unquote(parts.path)).resolve()
                if not target.is_relative_to(root) or not target.exists():
                    issues.append({"line":n,"file":ref,"section":heading})
        elif line.strip() and not line.startswith("#"):
            sections[heading].append(("command",line.strip()))
            try:
                items = shlex.split(line, posix=True)
            except ValueError:
                issues.append(dict(line=n, section=heading, error="quotes"))
                continue
            for item in items:
                if item.endswith((".py",".txt",".toml",".cmd",".js",".sh",".yml")):
                    q = (root/item).resolve()
                    if not q.is_relative_to(root) or not q.is_file():
                        issues.append({"line":n,"file":item,"section":heading})
    if fence:
        issues.append(dict(line=n, error="unclosed fence",section=heading))
    return sections, issues


def docs(first,second=None):
    a,bad = review_readme(first)
    result = dict(broken=bad)
    if second:
        b,bad2 = review_readme(second)
        result["translation_broken"] = bad2
        result["different"] = sorted(k for k in a.keys()|b.keys() if a.get(k)!=b.get(k))
    result["passed"] = not any(result.values())
    return result


def offline(folder, steps):
    """Fulfill localhost only, from an explicitly selected static app bundle."""
    from playwright.sync_api import sync_playwright
    root = Path(folder).resolve(strict=True)
    if not (root/"index.html").is_file():
        raise ValueError("Falta index.html.")
    allowed = {".html",".js",".css",".woff",".woff2",".png",".jpg",".webp",".svg",".wasm",
               ".mp3",".wav",".mjs",".json",".webmanifest",".ico",".ogg",".jpeg",".gif"}
    result = {}
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(channel="chrome",headless=True)
        except Exception:
            browser = pw.chromium.launch(headless=True)
        try:
            for mode in ("local","offline"):
                ctx = browser.new_context(service_workers="block",accept_downloads=False)
                state = {"steps":[],"missing":[], "errors":0}
                result[mode] = state
                def serve(route):
                    u = urlsplit(route.request.url)
                    rel = unquote(u.path.lstrip("/")) or "index.html"
                    p = (root/rel).resolve()
                    if (u.netloc!="127.0.0.1" or not p.is_relative_to(root) or
                        any(x.startswith(".") for x in p.relative_to(root).parts) or
                        p.suffix.lower() not in allowed or not p.is_file() or state.get("cut")):
                        state["missing"].append(Path(rel).name[:80])
                        route.abort()
                    else:
                        route.fulfill(path=p, content_type=mimetypes.guess_type(p.name)[0] or "application/octet-stream",
                                      headers={"Content-Security-Policy":"default-src 'self' data: blob: 'unsafe-inline' 'unsafe-eval'; form-action 'none'; object-src 'none'"})
                ctx.route("**/*",serve)
                page = ctx.new_page()
                page.on("pageerror",lambda e:state.update(errors=state["errors"]+1))
                page.set_default_timeout(3000)
                page.goto("http://127.0.0.1/",wait_until="networkidle")
                if mode=="offline":
                    state["cut"] = True
                    ctx.set_offline(True)
                for action in steps:
                    typ,_,value=action.partition("=")
                    try:
                        if typ=="click":
                            page.locator(value).first.click(timeout=2000)
                        elif typ=="see":
                            page.locator(value).first.wait_for(state="visible",timeout=2000)
                        elif typ=="text":
                            page.get_by_text(value,exact=False).first.wait_for(state="visible",timeout=2000)
                        elif typ=="key":
                            page.keyboard.press(value)
                        else:
                            raise ValueError("step")
                        state["steps"].append(True)
                    except Exception:
                        state["steps"].append(False)
                        break
                page.wait_for_timeout(350)
                state.pop("cut",None)
                ctx.close()
        finally:
            browser.close()
    result["passed"] = all(all(s["steps"]) and not s["errors"] and not s["missing"] for s in result.values())
    return result
