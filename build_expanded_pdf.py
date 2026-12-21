from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, KeepTogether
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "theory_variant_13.txt"
EXISTING = ROOT / "Prakticheskie_raboty_BZhD_variant_13.pdf"
THEORY_PDF = ROOT / "theory_part.pdf"
OUTPUT = EXISTING

font_regular = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
font_bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
pdfmetrics.registerFont(TTFont("DejaVu", font_regular))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", font_bold))

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitleRu", fontName="DejaVu-Bold", fontSize=20, leading=27, alignment=TA_CENTER, spaceAfter=12))
styles.add(ParagraphStyle(name="CoverSubRu", fontName="DejaVu", fontSize=13, leading=19, alignment=TA_CENTER, textColor=colors.HexColor("#344054")))
styles.add(ParagraphStyle(name="H1Ru", fontName="DejaVu-Bold", fontSize=14, leading=19, spaceBefore=12, spaceAfter=8, textColor=colors.HexColor("#163A5F"), keepWithNext=True))
styles.add(ParagraphStyle(name="H2Ru", fontName="DejaVu-Bold", fontSize=11, leading=15, spaceBefore=9, spaceAfter=5, keepWithNext=True))
styles.add(ParagraphStyle(name="BodyRu", fontName="DejaVu", fontSize=9.4, leading=14, alignment=TA_JUSTIFY, spaceAfter=7))
styles.add(ParagraphStyle(name="SmallRu", fontName="DejaVu", fontSize=9, leading=13, alignment=TA_CENTER))

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("DejaVu", 8)
    canvas.setFillColor(colors.HexColor("#667085"))
    canvas.drawString(20*mm, 12*mm, "БЖД • Вариант № 13 • Теоретическая часть")
    canvas.drawRightString(A4[0]-20*mm, 12*mm, f"Страница {doc.page}")
    canvas.restoreState()

raw = SOURCE.read_text(encoding="utf-8")
lines = raw.splitlines()
story = [
    Spacer(1, 45*mm),
    Paragraph("ПРАКТИЧЕСКИЕ РАБОТЫ<br/>ПО БЕЗОПАСНОСТИ ЖИЗНЕДЕЯТЕЛЬНОСТИ", styles["CoverTitleRu"]),
    Spacer(1, 8*mm),
    Paragraph("ВАРИАНТ № 13", styles["CoverTitleRu"]),
    Spacer(1, 8*mm),
    Paragraph("Расширенная теоретическая часть<br/>и исходная расчётная часть", styles["CoverSubRu"]),
    Spacer(1, 60*mm),
    Paragraph("Учебная работа", styles["SmallRu"]),
    PageBreak(),
]
first_content = True
for line in lines:
    s = line.strip()
    if not s:
        continue
    if s.startswith("РАСШИРЕННАЯ ТЕОРЕТИЧЕСКАЯ ЧАСТЬ"):
        continue
    if s.startswith("Практические работы по дисциплине"):
        continue
    if s == "Вариант № 13":
        continue
    if s in ("Назначение пособия", "ОБЩИЙ ВЫВОД"):
        story.append(Paragraph(escape(s), styles["H1Ru"]))
        continue
    if s.startswith("ПРАКТИЧЕСКАЯ РАБОТА №"):
        if not first_content:
            story.append(PageBreak())
        first_content = False
        story.append(Paragraph(escape(s), styles["H1Ru"]))
        continue
    if len(s) < 120 and (s[:2].isdigit() and "." in s[:4]):
        story.append(Paragraph(escape(s), styles["H2Ru"]))
        continue
    story.append(Paragraph(escape(s), styles["BodyRu"]))

doc = SimpleDocTemplate(
    str(THEORY_PDF), pagesize=A4,
    rightMargin=20*mm, leftMargin=20*mm,
    topMargin=18*mm, bottomMargin=20*mm,
    title="Расширенная теория БЖД, вариант 13",
    author="Учебная работа"
)
doc.build(story, onFirstPage=footer, onLaterPages=footer)

if not EXISTING.exists():
    raise FileNotFoundError("Исходный PDF с расчётами не найден; исходная версия не будет перезаписана.")

writer = PdfWriter()
for page in PdfReader(str(THEORY_PDF)).pages:
    writer.add_page(page)
writer.add_outline_item("Расширенная теоретическая часть", 0)
calc_reader = PdfReader(str(EXISTING))
calc_start = len(writer.pages)
for page in calc_reader.pages:
    writer.add_page(page)
writer.add_outline_item("Расчётная часть и ответы", calc_start)
tmp = OUTPUT.with_suffix(".tmp.pdf")
with tmp.open("wb") as f:
    writer.write(f)
tmp.replace(OUTPUT)
print(f"Created {OUTPUT.name}: {len(PdfReader(str(OUTPUT)).pages)} pages")
