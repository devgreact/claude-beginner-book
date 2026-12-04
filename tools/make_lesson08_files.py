"""08차시 실습 파일 4개를 원고에서 만듭니다.

사용법 (교재 폴더에서):  python tools/make_lesson08_files.py

- assets/08/_sample-report.md      -> assets/08/sample-report.pdf
- assets/08/_sample-report-2.md    -> assets/08/sample-report-2.pdf
- assets/08/sample-instructor-notice.txt -> assets/08/sample-instructor-notice.docx
- assets/08/sample-digital-courses.txt   -> assets/08/sample-digital-courses.xlsx

PDF는 Chrome(또는 Edge)의 'PDF로 저장' 기능으로 만듭니다. 글자를 마우스로 고를 수 있는 PDF가 됩니다.
필요한 것: python-docx, openpyxl
"""

import html
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

ROOT = Path(__file__).resolve().parent.parent
A08 = ROOT / "assets" / "08"
FONT = "맑은 고딕"

BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


# ---------- PDF ----------

def split_pages(md_text):
    """'===== N쪽 =====' 표시로 쪽을 나눕니다. 첫 표시 앞(강사용 안내)은 버립니다."""
    parts = re.split(r"^===== *(\d+)쪽 *=====\s*$", md_text, flags=re.M)
    return [(int(parts[i]), parts[i + 1].strip("\n")) for i in range(1, len(parts), 2)]


def inline(text):
    return html.escape(text)


def page_body_to_html(body):
    """원고의 쪽 하나를 HTML로 바꿉니다. 쪽 번호 줄(— N —)은 따로 꼬리말로 붙입니다."""
    lines = body.split("\n")
    out, footer, i = [], "", 0
    while i < len(lines):
        line = lines[i].rstrip()
        s = line.strip()
        if not s:
            i += 1
            continue
        if re.fullmatch(r"— *\d+ *—", s):
            footer = s
            i += 1
            continue
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r"-{3,}", c) for c in cells):
                    rows.append(cells)
                i += 1
            t = ["<table>"]
            for r, cells in enumerate(rows):
                tag = "th" if r == 0 else "td"
                cls = ' class="total"' if r > 0 and cells[0] == "합계" else ""
                t.append(f"<tr{cls}>" + "".join(
                    f'<{tag}{" class=num" if r > 0 and k > 0 else ""}>{inline(c)}</{tag}>'
                    for k, c in enumerate(cells)) + "</tr>")
            t.append("</table>")
            out.append("".join(t))
            continue
        indent = len(line) - len(line.lstrip())
        if re.match(r"^[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ]\.", s):
            out.append(f"<h2>{inline(s)}</h2>")
        elif s.startswith("- "):
            out.append(f'<p class="li l{1 if indent else 0}">· {inline(s[2:])}</p>')
        elif re.match(r"^\d+\. ", s):
            out.append(f'<p class="num-item">{inline(s)}</p>')
        elif s.startswith("※"):
            out.append(f'<p class="note">{inline(s)}</p>')
        elif re.search(r"\(단위:", s):
            out.append(f'<p class="caption">{inline(s)}</p>')
        else:
            out.append(f"<p>{inline(s)}</p>")
        i += 1
    return "\n".join(out), footer


CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font-family: 'Malgun Gothic', '맑은 고딕', sans-serif; color: #111; font-size: 11pt; line-height: 1.7; }
.page { width: 210mm; height: 297mm; padding: 25mm 22mm 18mm; position: relative; page-break-after: always; overflow: hidden; }
.page:last-child { page-break-after: auto; }
.footer { position: absolute; bottom: 14mm; left: 0; right: 0; text-align: center; font-size: 10pt; }
h2 { font-size: 14pt; margin: 4mm 0 3mm; }
p { margin: 1.2mm 0; }
.li.l1 { padding-left: 8mm; }
.num-item { margin-top: 2.5mm; }
.caption { font-weight: bold; margin-top: 4mm; }
.note { margin-top: 6mm; font-size: 10pt; }
table { border-collapse: collapse; width: 100%; margin: 2mm 0 4mm; font-size: 10.5pt; }
th, td { border: 1px solid #555; padding: 1.6mm 3mm; }
th { background: #eee; }
td.num { text-align: right; }
tr.total td { font-weight: bold; background: #f6f6f6; }
.title { font-size: 18pt; font-weight: bold; text-align: center; margin: 0 0 3mm; }
.title + p, .title + p + p { text-align: center; }
.title + p + p { margin-bottom: 8mm; }
.cover { display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; }
.cover p:first-child { font-size: 22pt; font-weight: bold; margin-bottom: 10mm; }
.cover p { font-size: 13pt; }
"""


def build_html(md_path):
    pages = split_pages(md_path.read_text(encoding="utf-8"))
    divs = []
    for n, body in pages:
        content, footer = page_body_to_html(body)
        is_cover = n == 1 and "Ⅰ." not in body and "1. " not in body
        cls = "page cover" if is_cover else "page"
        if n == 1 and not is_cover:  # 표지가 따로 없는 보고서: 첫 줄을 제목으로
            content = content.replace("<p>", '<p class="title">', 1)
        divs.append(f'<div class="{cls}">{content}<div class="footer">{inline(footer)}</div></div>')
    return f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(divs)}</body></html>', len(pages)


def find_browser():
    for b in BROWSERS:
        if Path(b).exists():
            return b
    sys.exit("Chrome 또는 Edge를 찾지 못했습니다.")


def make_pdf(md_name, pdf_name):
    page_html, n = build_html(A08 / md_name)
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "page.html"
        src.write_text(page_html, encoding="utf-8")
        out = A08 / pdf_name
        subprocess.run([find_browser(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={out}", src.as_uri()],
                       check=True, capture_output=True, timeout=120)
    print(f"만듦: {pdf_name} ({n}쪽)")


# ---------- 워드 ----------

def set_font(run, size=None, bold=None):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def add_par(doc, text, size=11, bold=False, indent_cm=0):
    p = doc.add_paragraph()
    if indent_cm:
        p.paragraph_format.left_indent = Pt(indent_cm * 28.35)
    set_font(p.add_run(text), size, bold)
    return p


def add_table(doc, header, rows):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    for k, h in enumerate(header):
        cell = t.rows[0].cells[k]
        cell.text = ""
        set_font(cell.paragraphs[0].add_run(h), 10.5, True)
    for r in rows:
        cells = t.add_row().cells
        for k, v in enumerate(r):
            cells[k].text = ""
            set_font(cells[k].paragraphs[0].add_run(v), 10.5)
    doc.add_paragraph()


def make_docx():
    raw = (A08 / "sample-instructor-notice.txt").read_text(encoding="utf-8")
    body = raw.split("\n----\n", 1)[1].strip("\n")
    lines = [l.rstrip() for l in body.split("\n")]

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = FONT
    style.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)

    title = add_par(doc, lines[0].strip(), size=16, bold=True)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 번호 항목별로 묶기
    sections, intro, cur = [], [], None
    for l in lines[1:]:
        s = l.strip()
        if not s:
            continue
        m = re.match(r"^(\d+)\. (.+)$", s)
        if m:
            cur = [s, []]
            sections.append(cur)
        elif cur is None:
            intro.append(s)
        else:
            cur[1].append(s[2:] if s.startswith("- ") else s)

    for s in intro:
        add_par(doc, s)

    for head, items in sections:
        add_par(doc, head, size=12, bold=True)
        if "모집 분야" in head:
            rows = []
            for it in items:
                field, rest = it.split(":", 1)
                courses = rest.split("(")[0].strip()
                count = rest.split("(")[1].rstrip(")").strip()
                rows.append([field.strip(), courses, count])
            add_table(doc, ["분야", "과정", "모집 인원"], rows)
        elif "추진 일정" in head:
            add_table(doc, ["구분", "일정"], [[x.strip() for x in it.split(":", 1)] for it in items])
        else:
            for it in items:
                add_par(doc, "- " + it, indent_cm=0.6)

    doc.save(A08 / "sample-instructor-notice.docx")
    print("만듦: sample-instructor-notice.docx")


# ---------- 엑셀 ----------

def make_xlsx():
    rows = [l.split("\t") for l in (A08 / "sample-digital-courses.txt").read_text(encoding="utf-8").strip().split("\n")]
    wb = Workbook()
    ws = wb.active
    ws.title = "디지털 과정 실적"
    thin = Side(style="thin", color="888888")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for r, row in enumerate(rows, start=1):
        for c, v in enumerate(row, start=1):
            if r > 1 and c >= 3:
                v = float(v) if "." in v else int(v)
            cell = ws.cell(row=r, column=c, value=v)
            cell.border = border
            cell.font = Font(name=FONT, bold=(r == 1))
            if r == 1:
                cell.fill = PatternFill("solid", fgColor="DDEBF7")
                cell.alignment = Alignment(horizontal="center")
            if r > 1 and c == 7:
                cell.number_format = "0.0"
    for col, w in zip("ABCDEFG", [22, 10, 8, 8, 8, 8, 9]):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A2"
    wb.save(A08 / "sample-digital-courses.xlsx")
    print(f"만듦: sample-digital-courses.xlsx ({len(rows) - 1}개 과정)")


if __name__ == "__main__":
    make_pdf("_sample-report.md", "sample-report.pdf")
    make_pdf("_sample-report-2.md", "sample-report-2.pdf")
    make_docx()
    make_xlsx()
