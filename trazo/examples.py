"""Printable, fictional scanner fixtures."""
from io import BytesIO
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor

TITLES = ["Islas del lago", "Camino de piedra", "Cielo del sur",
          "La totora", "Aves de altura", "Viento de julio"]


def example(numbers, *, marks=None, address="https://example.org/", internal=False):
    out = BytesIO()
    c = Canvas(out, pagesize=(360, 480), invariant=True)
    c.setTitle("Cuaderno de campo · Demostración")
    for i, n in enumerate(numbers):
        color = "#245bc6" if n % 2 else "#d5522e"
        pale = "#e0edfc" if n % 2 else "#fee6d4"
        c.bookmarkPage(str(i))
        if marks:
            c.addOutlineEntry(marks[i], str(i))
        def text(x, y, words, size, font="Helvetica-Bold", ink="#1b263e"):
            c.setFillColor(HexColor(ink))
            c.setFont(font, size)
            c.drawString(x, y, words)
        c.setFillColor(HexColor("#fffef9"))
        c.rect(0, 0, 360, 480, fill=1, stroke=0)
        text(24, 442, "ALTIPLANO   /   PUNO", 12)
        text(257, 442, "CAMPO    01", 12, ink=color)
        c.setStrokeColor(HexColor("#1b263e"))
        c.line(24, 426, 336, 426)
        text(18, 300, f"{n:02d}", 131, ink=color)
        c.setFillColor(HexColor(pale))
        c.circle(277, 350, 51, stroke=0, fill=1)
        c.setFillColor(HexColor(color))
        c.circle(277, 350, 33, stroke=0, fill=1)
        for layer in range(3):
            c.setFillColor(HexColor([pale, color, "#192d4c"][layer]))
            p = c.beginPath()
            y = 235 - 25*layer
            p.moveTo(24, 140)
            for j in range(7):
                p.lineTo(24 + 52*j, y + ((j*7+n*3+layer*5) % 11) * 6)
            p.lineTo(336, 140)
            p.close()
            c.drawPath(p, fill=1, stroke=0)
        c.setStrokeColor(HexColor("#192d4c"))
        for y in range(125, 136, 5):
            c.line(24, y, 336, y)
        text(24, 83, TITLES[(n-1) % 6], 28, "Times-Bold")
        text(24, 53, "Cuaderno de campo  /  Ejemplo ficticio", 15, "Helvetica")
        text(24, 23, "ANVERSO" if n % 2 else "REVERSO", 11, ink=color)
        text(248, 23, "TRAZO   /   PDF", 11)
        if address:
            c.linkURL(address, (24, 17, 104, 38), relative=0)
        if internal and i == 0:
            c.linkRect("", str(len(numbers)-1), (198, 14, 336, 38), thickness=0)
        c.showPage()
    c.save()
    return out.getvalue()


def stacks(pairs=2, missing=False):
    if pairs not in range(1, 51) or (missing and pairs == 1):
        raise ValueError("Usa entre 1 y 50 pares.")
    return [example(list(range(1, pairs*2, 2))),
            example(list(range(pairs*2, 2 if missing else 0, -2)))]
