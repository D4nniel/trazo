"""Split, compare and inspect PDFs. Reports do not include form values."""
from io import BytesIO
import re
import unicodedata
from zipfile import ZIP_DEFLATED, ZipFile
from difflib import SequenceMatcher
from PIL import Image
from .replay import read_pdf, compose, pdfium, raster, digest, links


def bookmarks(doc, all_levels=False):
    def walk(items):
        for item in items:
            if isinstance(item, list):
                if all_levels:
                    yield from walk(item)
            else:
                yield (doc.get_destination_page_number(item), str(item.title))
    return list(walk(doc.outline))


def safe_name(raw, used):
    title = unicodedata.normalize("NFC", raw)
    title = re.sub(r'[/\\:*?"<>|\x00-\x1f\u202a-\u202e\u2066-\u2069]', "_", title)
    title = re.sub(r"\s+", " ", title).strip(". ")[:100].rstrip(". ") or "Parte"
    if re.fullmatch(r"(?:con|prn|aux|nul|com[0-9¹²³]|lpt[0-9¹²³])", title.split(".")[0].rstrip(), re.I):
        title = "_"+title
    proposed, n = title, 1
    while proposed.casefold() in used:
        n += 1
        proposed = f"{title} ({n})"
    used.add(proposed.casefold())
    return proposed+".pdf"


def patch_candidate(image):
    """Look for narrow-wide-narrow-wide bars near the leading edge.
    Orientation matters. A 180° turn can turn Type III into Type T.
    """
    gray = image.convert("L")
    for edge in (gray, gray.transpose(Image.Transpose.TRANSPOSE)):
        w, h = edge.size
        half = min(h, int(h*.40))
        data = edge.crop((0,0,w,half))
        for left in (0.05, 0.27, 0.49, 0.70):
            band = data.crop((int(w*left),0,int(w*(left+.22)),half))
            dark = [v < 65 for v in band.resize((1,half), Image.Resampling.BOX).tobytes()]
            starts = [i for i, v in enumerate(dark) if v and (i == 0 or not dark[i-1])]
            ends = [i+1 for i, v in enumerate(dark) if v and (i+1==len(dark) or not dark[i+1])]
            for j in range(len(starts)-3):
                sizes = [ends[k]-starts[k] for k in range(j,j+4)]
                gaps = [starts[k+1]-ends[k] for k in range(j,j+3)]
                thin = [sizes[0],sizes[2],*gaps]
                avg = sum(thin)/len(thin)
                if (avg >= 3 and all(.72 < v/avg < 1.30 for v in thin)
                        and all(1.97 < v/avg < 3.05 for v in sizes[1::2])):
                    return True
    return False


def split_plan(raw, mode):
    doc = read_pdf(raw)
    n = len(doc.pages)
    parts = []
    used = set()
    separators = []
    if mode == "bookmarks":
        heads = bookmarks(doc)
        positions = [p for p,_ in heads]
        if not heads or None in positions or positions != sorted(set(positions)):
            raise ValueError("Revisa los marcadores principales. Deben apuntar a páginas distintas en orden.")
        if positions[0] != 0:
            heads.insert(0, (0, "Preliminares"))
        for (start, title), end in zip(heads, [i for i,_ in heads[1:]]+[n]):
            parts.append(dict(file=safe_name(title,used), start=start+1, end=end))
    elif mode == "patch":
        with pdfium.PdfDocument(raw) as renderer:
            separators = [i+1 for i in range(n) if patch_candidate(raster(renderer,i,1400))]
        if not separators:
            raise ValueError("No hay separadores candidatos en la parte superior o izquierda.")
        for prev, end in zip([0,*separators],[*separators,n+1]):
            if prev+1 < end:
                parts.append(dict(file=f"Lote-{len(parts)+1:03}.pdf", start=prev+1, end=end-1))
        if not parts:
            raise ValueError("No hay páginas de contenido.")
    else:
        raise ValueError("Revisa el modo de separación.")
    return {"parts":parts,"excluded":separators}


def split_zip(raw, plan):
    dest = BytesIO()
    with ZipFile(dest, "w", ZIP_DEFLATED) as z:
        for part in plan["parts"]:
            rows = [[0,i,0] for i in range(part["start"]-1,part["end"])]
            data, _ = compose([raw],rows)
            z.writestr(part["file"],data)
    return dest.getvalue()


def compare(a,b):
    docs = [read_pdf(data) for data in (a,b)]
    counts = [len(d.pages) for d in docs]
    differences = []
    with pdfium.PdfDocument(a) as left, pdfium.PdfDocument(b) as right:
        for i in range(max(counts)):
            if i >= min(counts):
                changes = ["removed" if i>=counts[1] else "added"]
            else:
                def fingerprint(doc, renderer):
                    p = doc.pages[i]
                    return {"rotation":p.rotation, "text":p.extract_text(),
                            "links":links(doc,i), "size":tuple(p.mediabox),
                            "pixels":digest(raster(renderer,i,850))}
                x,y = fingerprint(docs[0],left),fingerprint(docs[1],right)
                changes = [k for k in x if x[k]!=y[k]]
            if changes:
                differences.append({"page":i+1,"changes":changes})
    outlines = bookmarks(docs[0], True) != bookmarks(docs[1], True)
    return {"counts":counts, "bookmarks_changed":outlines, "pages":differences,
            "passed":not differences and not outlines}


def fields(a,b):
    def types(raw):
        return {k:str(v.get("/FT","")) for k,v in (read_pdf(raw).get_fields() or {}).items()}
    x,y = types(a),types(b)
    removed,added = sorted(x.keys()-y.keys()),sorted(y.keys()-x.keys())
    candidates = {}
    for source in removed:
        options = [(SequenceMatcher(None,source.casefold(),target.casefold()).ratio(),target)
                   for target in added if x[source] == y[target]]
        candidates[source] = [n for score,n in sorted(options,reverse=True)[:3] if score >= 0.50]
    return dict(removed=removed,added=added,review=candidates,
                type_changed=sorted(k for k in x.keys()&y.keys() if x[k]!=y[k]),
                identical_names=sorted(k for k in x.keys()&y.keys() if x[k]==y[k]))
