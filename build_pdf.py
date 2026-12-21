from pathlib import Path
import subprocess
import markdown
from bs4 import BeautifulSoup, NavigableString, Tag
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, KeepTogether
)

ROOT = Path(__file__).resolve().parent
MD = ROOT / "Практические_работы_БЖД_вариант_13.md"
PDF = ROOT / "Prakticheskie_raboty_BZhD_variant_13.pdf"

font_regular = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
font_bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
pdfmetrics.registerFont(TTFont("DejaVu", font_regular))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", font_bold))
pdfmetrics.registerFontFamily("DejaVu", normal="DejaVu", bold="DejaVu-Bold",
                              italic="DejaVu", boldItalic="DejaVu-Bold")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="BodyRu", parent=styles["BodyText"], fontName="DejaVu",
    fontSize=8.7, leading=12.2, spaceAfter=5, alignment=TA_LEFT))
styles.add(ParagraphStyle(name="TitleRu", fontName="DejaVu-Bold", fontSize=19,
    leading=24, alignment=TA_CENTER, spaceAfter=12))
styles.add(ParagraphStyle(name="H1Ru", fontName="DejaVu-Bold", fontSize=15,
    leading=19, spaceBefore=13, spaceAfter=8, keepWithNext=True))
styles.add(ParagraphStyle(name="H2Ru", fontName="DejaVu-Bold", fontSize=11.5,
    leading=15, spaceBefore=9, spaceAfter=5, keepWithNext=True))
styles.add(ParagraphStyle(name="H3Ru", fontName="DejaVu-Bold", fontSize=9.8,
    leading=13, spaceBefore=7, spaceAfter=4, keepWithNext=True))
styles.add(ParagraphStyle(name="CellRu", fontName="DejaVu", fontSize=7.1,
    leading=9.2, spaceAfter=0))
styles.add(ParagraphStyle(name="SmallRu", fontName="DejaVu", fontSize=7.5,
    leading=10, spaceAfter=4))
styles.add(ParagraphStyle(name="BulletRu", fontName="DejaVu", fontSize=8.5,
    leading=11.5, leftIndent=12, firstLineIndent=-7, spaceAfter=3))

def clean_html(node):
    # ReportLab Paragraph supports a useful subset of HTML.
    raw = "".join(str(x) for x in node.contents)
    raw = raw.replace("<strong>", "<b>").replace("</strong>", "</b>")
    raw = raw.replace("<em>", "<i>").replace("</em>", "</i>")
    raw = raw.replace("<code>", "<font name='DejaVu-Bold'>").replace("</code>", "</font>")
    raw = raw.replace("<br/>", "<br/>").replace("<br>", "<br/>")
    return raw

def para(text, style="BodyRu"):
    text = text.strip()
    if not text:
        return None
    return Paragraph(text, styles[style])

def build_table(tag):
    rows = []
    for tr in tag.find_all("tr"):
        cells = []
        for td in tr.find_all(["th", "td"], recursive=False):
            cell_html = clean_html(td).strip()
            cells.append(Paragraph(cell_html or " ", styles["CellRu"]))
        if cells:
            rows.append(cells)
    if not rows:
        return None
    ncols = max(len(r) for r in rows)
    for r in rows:
        while len(r) < ncols:
            r.append(Paragraph(" ", styles["CellRu"]))
    avail = A4[0] - 34*mm
    widths = [avail/ncols]*ncols
    t = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("FONTNAME", (0,0), (-1,-1), "DejaVu"),
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#E8EDF3")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.HexColor("#182536")),
        ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#8994A3")),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 4),
        ("RIGHTPADDING", (0,0), (-1,-1), 4),
        ("TOPPADDING", (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
    ]))
    return t

def add_page(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setFont("DejaVu", 7)
    canvas.setFillColor(colors.HexColor("#5B6572"))
    canvas.drawString(17*mm, 10*mm, "БЖД · вариант 13")
    canvas.drawRightString(w-17*mm, 10*mm, f"Страница {doc.page}")
    canvas.setStrokeColor(colors.HexColor("#C8CDD4"))
    canvas.line(17*mm, 14*mm, w-17*mm, 14*mm)
    canvas.restoreState()

source = MD.read_text(encoding="utf-8")
html = markdown.markdown(source, extensions=["tables", "fenced_code", "sane_lists"])
soup = BeautifulSoup(html, "html.parser")
story = []
for node in soup.contents:
    if isinstance(node, NavigableString):
        continue
    if not isinstance(node, Tag):
        continue
    name = node.name.lower()
    if name == "h1":
        story.append(Paragraph(clean_html(node), styles["TitleRu"] if not story else styles["H1Ru"]))
    elif name == "h2":
        story.append(Paragraph(clean_html(node), styles["H1Ru"]))
    elif name == "h3":
        story.append(Paragraph(clean_html(node), styles["H2Ru"]))
    elif name == "p":
        p = para(clean_html(node))
        if p: story.append(p)
    elif name == "table":
        t = build_table(node)
        if t:
            story.extend([Spacer(1, 3), t, Spacer(1, 7)])
    elif name in ("ul", "ol"):
        for li in node.find_all("li", recursive=False):
            p = para("• " + clean_html(li), "BulletRu")
            if p: story.append(p)
        story.append(Spacer(1, 3))
    elif name == "hr":
        story.extend([Spacer(1, 5), HRFlowable(width="100%", thickness=0.6,
            color=colors.HexColor("#AAB3BE")), Spacer(1, 7)])
    elif name == "blockquote":
        story.append(Paragraph(clean_html(node), styles["SmallRu"]))
    elif name == "pre":
        story.append(Paragraph(clean_html(node).replace("&lt;", "<").replace("&gt;", ">"),
                               styles["SmallRu"]))

doc = SimpleDocTemplate(str(PDF), pagesize=A4, rightMargin=17*mm, leftMargin=17*mm,
    topMargin=17*mm, bottomMargin=19*mm, title="Практические работы БЖД — вариант 13",
    author="Студенческая работа")
doc.build(story, onFirstPage=add_page, onLaterPages=add_page)
print(f"Created {PDF} ({PDF.stat().st_size} bytes)")
