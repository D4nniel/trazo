"""Loopback-only, stateless service. No disk uploads, no arbitrary file routes."""
from base64 import b64encode, b64decode
import json
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from socket import SHUT_WR
from threading import Lock, Timer
from time import monotonic
import webbrowser
from .examples import stacks
from .incident import report
from .replay import compose, read_pdf, raster, pdfium, layout_order
from .skills import ROOT, skill_files, package, demo_spec, draft

LOCK = Lock()  # PDFium is not thread safe.
WEB = ROOT / "web"
STATIC = {"/": ("index.html","text/html; charset=utf-8"),
          "/studio.css": ("studio.css","text/css"),
          "/app.js": ("app.js","text/javascript"),
          "/capture.js": ("capture.js","text/javascript"),
          "/extras.js": ("extras.js","text/javascript"),
          "/mark.svg": ("mark.svg","image/svg+xml")}


def enc(raw):
    return b64encode(raw).decode("ascii")


def preview(data):
    n = len(read_pdf(data).pages)
    with pdfium.PdfDocument(data) as doc:
        pictures = []
        for i in range(n):
            image = raster(doc, i, size=356)
            f = BytesIO()
            image.save(f, format="JPEG", quality=86)
            pictures.append(enc(f.getvalue()))
    return pictures


def request(op, args):
    if op == "example":
        raw = stacks(int(args.get("n", 2)), bool(args.get("missing")))
        return {"files": [enc(x) for x in raw], "pages":[preview(x) for x in raw]}
    if op == "preview":
        return {"pages":preview(b64decode(args["data"], validate=True))}
    if op == "detail":
        raw=b64decode(args["data"],validate=True)
        doc=read_pdf(raw)
        page,turn=args["page"],args["turn"]
        if (type(page) is not int or not 0<=page<len(doc.pages) or
                type(turn) is not int or turn not in (0,90,180,270)):
            raise ValueError("Revisa la página seleccionada.")
        with pdfium.PdfDocument(raw) as pdf:
            image=raster(pdf,page,1600,rotation=turn)
            buffer=BytesIO()
            image.save(buffer,format="PNG")
        return {"image":enc(buffer.getvalue())}
    if op == "layout":
        rows=layout_order(args["layout"],args["counts"])
        return {"order":rows,"omitted":sum(args["counts"])-len(rows)}
    if op == "export":
        if not 1<=len(args["files"])<=2 or len(args["order"])>250:
            raise ValueError("Usa uno o dos archivos y hasta 250 páginas.")
        data, audit = compose([b64decode(x,validate=True) for x in args["files"]], args["order"])
        return {"pdf":enc(data), "audit":audit}
    if op == "issue":
        return {"text": report(args.get("missing", False))}
    if op == "draft":
        return draft(args)
    if op == "skill":
        files = skill_files(args)
        return {"md":files["SKILL.md"].decode(), "guide":files["guia.md"].decode(),
                "keys":files["teclado.md"].decode(),"zip":enc(package(args["slug"],files))}
    if op == "template":
        return demo_spec()
    if op == "extra":
        from .extras import api
        return api(args)
    raise ValueError("Operación desconocida.")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_data(self, data, mime, status=200):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data: blob:; "
                         "style-src 'self' 'unsafe-inline'; media-src blob: 'self'; connect-src 'self'; "
                         "object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.send_header("Permissions-Policy","microphone=(), camera=(), geolocation=()")
        self.end_headers()
        try:
            self.wfile.write(data)
        except (ConnectionError, TimeoutError):
            pass

    def setup(self):
        self.request.settimeout(40)
        super().setup()

    def drain(self):
        """Discard an unread body. Closing with pending data makes Windows drop the answer."""
        left, end = 2*1024*1024, monotonic()+2
        try:
            self.connection.settimeout(1)
            self.connection.shutdown(SHUT_WR)
            while left > 0 and monotonic() < end:
                chunk = self.rfile.read1(65536)
                if not chunk:
                    break
                left -= len(chunk)
        except OSError:
            pass

    def refuse(self, status):
        self.send_error(status)
        self.drain()

    def do_GET(self):
        if self.headers.get("Host") != self.server.host or self.path not in STATIC:
            return self.send_error(404)
        file, mime = STATIC[self.path]
        raw = (WEB/file).read_bytes()
        if self.path == "/":
            raw = raw.replace(b"__TOKEN__", self.server.token.encode())
        self.send_data(raw, mime)

    def do_POST(self):
        if (self.headers.get("Host") != self.server.host or
                self.headers.get("Origin") != "http://"+self.server.host or
                self.headers.get("X-Trazo") != self.server.token or
                self.headers.get_content_type() != "application/json" or not self.path.startswith("/api/")):
            return self.refuse(403)
        if self.headers.get("Transfer-Encoding") or len(self.headers.get_all("Content-Length",[])) != 1:
            return self.refuse(400)
        self.connection.settimeout(40)
        try:
            size = int(self.headers.get("Content-Length","0"))
            if not 0 < size <= 92*1024*1024:
                raise ValueError("Tamaño de solicitud inválido.")
            with LOCK:
                if self.path in ("/api/skill","/api/issue","/api/example","/api/template","/api/layout","/api/draft") and size>524288:
                    raise ValueError("Tamaño de solicitud inválido.")
                args = json.loads(self.rfile.read(size))
                data = request(self.path[5:], args)
            status = 200
        except Exception as exc:
            status = 400
            # Never forward parser traces, paths or document content.
            message = "Revisa el formato y el tamaño de los archivos."
            if type(exc) is ValueError and str(exc).startswith(
                    ("Usa ", "Se requiere","Cada ", "Pilas ", "Selecciona ", "Secuencia ", "Revisa ",
                     "El editor", "Estructura ", "Falló ", "Orientación ", "Diferencia ", "Enlace ",
                     "Sustituye ", "Nombre ", "La repetición", "No hay", "Los ", "Falta ", "Confirma ")):
                message = str(exc)[:220]
            data = {"error": message}
        self.send_data(json.dumps(data, ensure_ascii=False).encode(), "application/json", status)
        if status != 200:
            self.drain()


def create_server(port=0):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.host = "127.0.0.1:"+str(server.server_port)
    server.token = secrets.token_hex(24)
    return server


def serve(port=0, launch=True):
    with create_server(port) as server:
        url = "http://"+server.host
        print("Trazo  /  "+url+"\nCierra esta ventana o pulsa Ctrl+C para terminar.", flush=True)
        if launch:
            Timer(0.4, webbrowser.open, args=(url,)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
