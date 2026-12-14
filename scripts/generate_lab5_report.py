#!/usr/bin/env python3
"""PDF із журналу фактичних HTTP-запитів лабораторної №5."""
import json
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, LongTable, TableStyle

root = Path(__file__).resolve().parents[1]
records = json.loads((root / "docs/Lab5_http_results.json").read_text(encoding="utf-8"))
if not records or any(r["status"] != r["expected"] for r in records):
    raise SystemExit("Не всі HTTP-перевірки пройдено.")
fonts = Path("/usr/share/fonts/truetype/dejavu")
pdfmetrics.registerFont(TTFont("Ua", str(fonts / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("UaBold", str(fonts / "DejaVuSans-Bold.ttf")))
body = ParagraphStyle("Body", fontName="Ua", fontSize=9, leading=13, spaceAfter=6)
small = ParagraphStyle("Small", parent=body, fontSize=7, leading=10, splitLongWords=True)
heading = ParagraphStyle("Heading", parent=body, fontName="UaBold", fontSize=16, leading=21)
def cell(text):
    return Paragraph(escape(str(text)), small)
story = [
    Paragraph("Лабораторна робота №5", heading),
    Paragraph("Реєстрація, автентифікація та авторизація в ASP.NET Core Identity", body),
    Paragraph("Проєкт MusicContest.REST (.NET 8, EF Core, SQLite). "
              "Звіт містить відповіді локально запущеного сервера під час автоматичної HTTP-перевірки. "
              "Ролі: Participant, Jury, Administrator. Токени та паролі приховано.", body),
    Spacer(1, 3*mm),
]
rows = [[cell(x) for x in ["Запит і сценарій", "Роль", "HTTP", "Фактична відповідь"]]]
for r in records:
    response = json.dumps(r["response"], ensure_ascii=False) if r["response"] is not None else "Без тіла відповіді"
    if len(response) > 230:
        response = response[:227] + "..."
    rows.append([cell(r["method"] + " " + r["path"] + "\n" + r["test"]),
                 cell(r["role"]), cell(r["status"]), cell(response)])
table = LongTable(rows, colWidths=[66*mm, 26*mm, 12*mm, 68*mm], repeatRows=1)
table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dce6ef")),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f3f6f8")]),
    ("GRID", (0, 0), (-1, -1), .35, colors.HexColor("#bac8d6")),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
]))
story.append(table)
story.append(Spacer(1, 4*mm))
story.append(Paragraph(f"Усі {len(records)} запитів повернули очікувані HTTP-коди. "
                       "401 підтверджує відсутність дійсної автентифікації, 403 підтверджує "
                       "відмову за недостатніх прав. Повний журнал: docs/Lab5_http_results.json. "
                       "Хмарне розгортання не виконувалося.", body))
def footer(canvas, doc):
    canvas.setFont("Ua", 8)
    canvas.drawRightString(191*mm, 10*mm, str(doc.page))
doc = SimpleDocTemplate(str(root / "docs/Lab5_Report.pdf"), pagesize=A4,
    leftMargin=19*mm, rightMargin=19*mm, topMargin=17*mm, bottomMargin=17*mm,
    title="Лабораторна робота №5. ASP.NET Core Identity")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
