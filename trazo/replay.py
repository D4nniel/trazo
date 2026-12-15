"""Self-contained, offline PDF runner shipped in reviewable skills."""
import argparse
import logging
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from collections import Counter

from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, NameObject
import pypdfium2 as pdfium

logging.getLogger("pypdf").setLevel(logging.CRITICAL + 1)
MAX_BYTES = 32 * 1024 * 1024
MAX_PAGES = 250


def read_pdf(data):
    if not data or len(data) > MAX_BYTES:
        raise ValueError("Usa un PDF de hasta 32 MiB.")
    reader = PdfReader(BytesIO(data))
    if reader.is_encrypted:
        raise ValueError("Se requiere una copia sin contraseña.")
    root = reader.root_object
    names = root.get("/Names")
    if ("/AA" in root or "/OpenAction" in root or "/AF" in root or
            (names and any(key in names.get_object() for key in ("/JavaScript", "/EmbeddedFiles")))):
        raise ValueError("Usa un documento sin acciones automáticas ni adjuntos.")
    if not 0 < len(reader.pages) <= MAX_PAGES:
        raise ValueError("Cada PDF debe tener entre 1 y 250 páginas.")
    for page in reader.pages:
        if "/AA" in page:
            raise ValueError("Usa un documento sin acciones automáticas.")
        for ref in page.get("/Annots", []):
            obj = ref.get_object()
            if ("/AA" in obj or obj.get("/Subtype") in ("/FileAttachment", "/RichMedia", "/Movie", "/Sound", "/Screen", "/3D")):
                raise ValueError("Usa un documento sin medios activos ni adjuntos.")
            if "/A" in obj:
                action = obj["/A"]
                if (action.get("/S") not in ("/URI", "/GoTo") or "/Next" in action or
                        ("/URI" in action and not str(action["/URI"]).lower().startswith(("https://","http://","mailto:")))):
                    raise ValueError("Usa un documento sin acciones especiales.")
    return reader


def interleave(a, b, reverse=True):
    if not a or a != b:
        raise ValueError(f"Pilas incompatibles ({a} y {b}). Revisa los reversos.")
    return [(source, n, 0) for i in range(a)
            for source, n in [(0, i), (1, b-1-i if reverse else i)]]


def raster(doc, index, size=540, rotation=0):
    page = doc[index]
    try:
        w, h = page.get_size()
        if not 0 < min(w, h) <= max(w, h) <= 50000:
            raise ValueError("Tamaño de página inválido.")
        bitmap = page.render(scale=size/max(w, h), rotation=rotation, draw_annots=True)
        try:
            return bitmap.to_pil().convert("RGB").copy()
        finally:
            bitmap.close()
    finally:
        page.close()


def digest(image):
    return sha256(str(image.size).encode() + image.tobytes()).hexdigest()


def links(reader, index):
    """Canonical URI and page destinations, without following URLs."""
    result = []
    for ref in reader.pages[index].get("/Annots", []):
        annot = ref.get_object()
        if annot.get("/Subtype") != "/Link":
            continue
        action = annot.get("/A", {})
        if hasattr(action, "get_object"):
            action = action.get_object()
        if "/URI" in action:
            result.append(("uri", str(action["/URI"])))
        dest = annot.get("/Dest", action.get("/D"))
        if isinstance(dest, str):
            d = reader.named_destinations.get(dest)
            result.append(("page", reader.get_destination_page_number(d) if d else None))
        elif isinstance(dest, (list, tuple)) and dest:
            target = dest[0]
            result.append(("page", reader.get_page_number(target.get_object())
                           if hasattr(target, "idnum") else None))
    return result


def compose(inputs, order):
    if not order or len(order) > MAX_PAGES:
        raise ValueError("Selecciona entre 1 y 250 páginas.")
    docs = [read_pdf(data) for data in inputs]
    targets = {}
    for i, row in enumerate(order):
        if len(row) != 3 or any(type(k) is not int for k in row):
            raise ValueError("Secuencia de páginas inválida.")
        s, p, r = row
        if (not 0 <= s < len(docs) or not 0 <= p < len(docs[s].pages)
                or r not in (0, 90, 180, 270) or (s, p) in targets):
            raise ValueError("Revisa las páginas, los duplicados y los giros.")
        targets[s, p] = i
    writer = PdfWriter()
    mapped = {}
    for s, reader in enumerate(docs):
        keep = [p for source, p, _ in order if source == s]
        if not keep:
            continue
        if reader.get_fields():
            raise ValueError("El editor de escaneos no modifica formularios activos.")
        offset = len(writer.pages)
        writer.append(reader, pages=keep, import_outline=True)
        for j, p in enumerate(keep):
            mapped[s, p] = writer.pages[offset+j]
    # append imports intra-document references together. Permute those same
    # objects in the new flat page tree, preserving their indirect references.
    tree = writer.root_object["/Pages"]
    if len(tree["/Kids"]) != len(order) or any(
            x.get_object().get("/Type") != "/Page" for x in tree["/Kids"]):
        raise ValueError("Estructura de páginas incompatible.")
    for s, p, r in order:
        if r:
            mapped[s, p].rotate(r)
    tree[NameObject("/Kids")] = ArrayObject([mapped[s, p].indirect_reference
                                             for s, p, _ in order])
    out = BytesIO()
    writer.write(out)
    data = out.getvalue()
    published = PdfReader(BytesIO(data))
    if len(published.pages) != len(order):
        raise ValueError("Falló el recuento de páginas.")
    renderers = []
    report = []
    try:
        for raw in [*inputs, data]:
            renderers.append(pdfium.PdfDocument(raw))
        for i, (s, p, r) in enumerate(order):
            a, b = docs[s].pages[p], published.pages[i]
            if (a.rotation + r) % 360 != b.rotation % 360:
                raise ValueError(f"Orientación incorrecta en la página {i+1}.")
            before = digest(raster(renderers[s], p, rotation=r))
            after = digest(raster(renderers[-1], i))
            if before != after:
                raise ValueError(f"Diferencia visual inesperada en la página {i+1}.")
            expected = [(kind, targets.get((s, dest)) if kind == "page" else dest)
                        for kind, dest in links(docs[s], p)]
            if (any(dest is None for _, dest in expected)
                    or Counter(expected) != Counter(links(published, i))):
                raise ValueError(f"Enlace sin destino o modificado en la página {i+1}.")
            report.append(dict(page=i+1, source=s+1, original=p+1, rotation=r,
                               pixels_sha256=after, links=len(expected)))
    finally:
        for renderer in renderers:
            renderer.close()
    return data, dict(inputs=[sha256(x).hexdigest() for x in inputs],
                      output=sha256(data).hexdigest(), pages=report)


def save_new(path, data):
    with Path(path).open("xb") as f:
        f.write(data)


def replay(front, back, output, reverse=True):
    paths = [Path(front), Path(back)]
    if paths[0].samefile(paths[1]):
        raise ValueError("Elige dos archivos distintos.")
    if Path(output).suffix.lower() != ".pdf":
        raise ValueError("La salida debe ser un PDF nuevo.")
    if any(p.stat().st_size > MAX_BYTES for p in paths):
        raise ValueError("Cada archivo debe pesar como máximo 32 MiB.")
    inputs = [p.read_bytes() for p in paths]
    order = interleave(*(len(read_pdf(x).pages) for x in inputs), reverse=reverse)
    data, audit = compose(inputs, order)
    if any(sha256(p.read_bytes()).hexdigest() != audit["inputs"][i]
           for i, p in enumerate(paths)):
        raise ValueError("Los originales cambiaron durante el proceso.")
    save_new(output, data)
    return audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Intercalar caras de un escaneo.")
    for key in ("front", "back", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--direct", action="store_true", help="Reversos en orden ascendente")
    args = parser.parse_args()
    try:
        audit = replay(args.front, args.back, args.output, not args.direct)
    except Exception as exc:
        reason = "La salida ya existe." if isinstance(exc, FileExistsError) else "Revisa los documentos, la ruta de salida y los permisos."
        if type(exc) is ValueError and str(exc).startswith(("Pilas incompatibles (","El editor de escaneos","Diferencia visual","Enlace sin destino")):
            reason = str(exc)
        parser.exit(2, f"Revisión necesaria. {reason}\n")
    print(f'OK · {len(audit["pages"])} páginas verificadas · SHA-256 {audit["output"]}')
