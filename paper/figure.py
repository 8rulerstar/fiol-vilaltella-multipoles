"""Draw the two-colour paths for the five-terminal example in the paper."""
from pathlib import Path

import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

fonts = Path(reportlab.__file__).parent / "fonts"
for name, filename in (("Vera", "Vera.ttf"), ("VeraBold", "VeraBd.ttf")):
    pdfmetrics.registerFont(TTFont(name, str(fonts / filename)))

c = Canvas(str(Path(__file__).with_name("paths.pdf")),
           pagesize=(416, 127), invariant=1, pageCompression=1,
           initialFontName="Vera")
c.setTitle("Two-colour paths at a star and a free edge")
c.setAuthor("8rulerstar")
ink = "#162F42"
muted = "#455E70"
positions = [113, 172, 231, 319, 382]
line = "#C9D6DE"
teal = "#00675E"
blue = "#235E9A"
rust = "#9B4324"


def label(x, y, text, colour=ink, size=9.2, bold=False, centre=True):
    c.setFont("VeraBold" if bold else "Vera", size)
    c.setFillColor(HexColor(colour))
    if centre:
        c.drawCentredString(x, y, text)
    else:
        c.drawString(x, y, text)


def arc(i, j, height, colours, colour):
    x, z = positions[i], positions[j]
    x += 2 if j - i == 1 and height < 40 else -3
    z -= 2 if j - i == 1 and height < 40 else -3
    y = 71
    c.setStrokeColor(HexColor(colour))
    c.setLineWidth(1.45)
    c.bezier(x, y, x, y + 4 * height / 3, z, y + 4 * height / 3, z, y)
    label((x + z) / 2, y + height + 3, colours, colour, 8.4, True)


arc(0, 2, 43, "1,3", blue)
arc(0, 1, 17, "1,2", teal)
arc(1, 2, 17, "2,3", rust)
arc(3, 4, 43, "1,2", teal)
arc(3, 4, 17, "2,3", rust)
for i, x in enumerate(positions):
    c.setFillColor(HexColor(ink))
    c.circle(x, 67, 8.4, fill=1, stroke=0)
    label(x, 63.8, str(i + 1), "#FFFFFF", 8.8, True)

c.setStrokeColor(HexColor(line))
c.setLineWidth(0.6)
c.line(274, 3, 274, 119)
for y in (36, 19):
    c.line(4, y, 409, y)
label(6, 64, "Terminal", muted, centre=False)
for y, title, entries in [(42, "Colour", [1, 2, 3, 2, 2]),
                          (25, "Paths assigned", [2, 1, 0, 2, 0]),
                          (8, "Choices", [3, 2, 1, 3, 1])]:
    label(6, y, title, muted, centre=False)
    for x, v in zip(positions, entries):
        label(x, y, str(v), teal if y == 8 else ink, bold=(y == 8))
c.showPage()
c.save()
