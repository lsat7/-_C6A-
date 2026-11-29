#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由结构化 JSON 生成 lsa_C6A_report.xlsx（5 个 Sheet，公式联动，缺失项标红）。"""
from __future__ import annotations

import json
from pathlib import Path

try:
    import openpyxl
except ImportError:
    import subprocess
    import sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet", "openpyxl>=3.1.0"])
    import openpyxl

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


def xl_color(css_hex: str) -> str:
    value = css_hex.removeprefix("#").upper()
    if len(value) != 6:
        raise ValueError(f"Expected #RRGGBB, got: {css_hex}")
    return "FF" + value


XL_PRIMARY = xl_color("#4472C4")
XL_DARK = xl_color("#2F5597")
XL_WHITE = xl_color("#FFFFFF")
XL_LIGHT = xl_color("#D9E2F3")
XL_BORDER = xl_color("#BFBFBF")
XL_GREEN_BG = xl_color("#C6EFCE")
XL_GREEN_FG = xl_color("#006100")
XL_YELLOW_BG = xl_color("#FFEB9C")
XL_YELLOW_FG = xl_color("#9C6500")
XL_RED_BG = xl_color("#FFC7CE")
XL_RED_FG = xl_color("#9C0006")
XL_GRAY = xl_color("#F2F2F2")

THIN = Side(style="thin", color=XL_BORDER)
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
HEAD_FILL = PatternFill("solid", fgColor=XL_PRIMARY)
HEAD_FONT = Font(name="微软雅黑", size=10, bold=True, color=XL_WHITE)
BODY_FONT = Font(name="微软雅黑", size=10)
TITLE_FONT = Font(name="微软雅黑", size=16, bold=True, color=XL_WHITE)
KPI_FONT = Font(name="微软雅黑", size=14, bold=True, color=XL_DARK)
WRAP = Alignment(wrap_text=True, vertical="center")

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "lsa_C6A_data"
OUT = ROOT / "lsa_C6A_report.xlsx"
records = json.loads((DATA / "submissions.json").read_text(encoding="utf-8"))["records"]
config = json.loads((DATA / "config.json").read_text(encoding="utf-8"))
challenges = list(config["challenges"].keys())
students = [s["student_id"] for s in config["students"]]
N = len(records)
FIRST, LAST = 2, N + 1  # 明细表数据区锚点：表头第1行，数据2..N+1

wb = Workbook()
wb.remove(wb.active)
wb.properties.title = "lsa_C6A_report"


def header(ws, row: int, cols: list[str]) -> None:
    for i, name in enumerate(cols, start=1):
        c = ws.cell(row=row, column=i, value=name)
        c.fill = HEAD_FILL
        c.font = HEAD_FONT
        c.border = BORDER
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = 28


def style_body(ws, start_row: int, end_row: int, max_col: int, wrap_cols: set[int] | None = None) -> None:
    wrap_cols = wrap_cols or set()
    for row in ws.iter_rows(min_row=start_row, max_row=end_row, max_col=max_col):
        for c in row:
            c.font = BODY_FONT
            c.border = BORDER
            c.alignment = WRAP if c.column in wrap_cols else Alignment(vertical="center")


def set_widths(ws, widths: dict[str, float]) -> None:
    for col, width in widths.items():
        ws.column_dimensions[col].width = width


def detail_rows(key: str) -> list[str]:
    return [f"{r['student']['student_id']}|{r['challenge']}" for r in records]


def flat(r: dict) -> dict:
    return {
        "student_id": r["student"]["student_id"],
        "name": r["student"]["name"],
        "challenge": r["challenge"],
        "submitted_at": r["submitted_at"] or "",
        "status": r["status"],
        "completeness": r["completeness"],
        "missing": "、".join(r["missing"]),
        "present": "、".join(f["filename"] for f in r["files"] if f["present"]),
        "notes": r["notes"],
    }


# ---------------- 1. 总览 ----------------
ws = wb.create_sheet("总览")
ws.merge_cells("A1:L1")
ws["A1"] = "Elite20 C6A 提交数据仪表盘 · 总览"
ws["A1"].fill = PatternFill("solid", fgColor=XL_DARK)
ws["A1"].font = TITLE_FONT
ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
ws.row_dimensions[1].height = 34

kpis = [
    ("A3", "提交记录", "A4", f"=COUNTA(时间线!A{FIRST}:A{LAST})", "0"),
    ("C3", "完整", "C4", f'=COUNTIF(时间线!F{FIRST}:F{LAST},"complete")', "0"),
    ("E3", "部分", "E4", f'=COUNTIF(时间线!F{FIRST}:F{LAST},"partial")', "0"),
    ("G3", "缺失", "G4", f'=COUNTIF(时间线!F{FIRST}:F{LAST},"missing")', "0"),
    ("I3", "完整率", "I4", '=IF(OR(A4="",A4=0),"",C4/A4)', "0.0%"),
    ("K3", "平均到位率", "K4", f'=IF(OR(COUNTA(时间线!G{FIRST}:G{LAST})=0), "", AVERAGE(时间线!G{FIRST}:G{LAST}))', "0.0%"),
]
for label_cell, label, value_cell, formula, fmt in kpis:
    ws[label_cell] = label
    ws[label_cell].font = Font(name="微软雅黑", size=10, color=XL_DARK, bold=True)
    ws[label_cell].fill = PatternFill("solid", fgColor=XL_LIGHT)
    ws[value_cell] = formula
    ws[value_cell].font = KPI_FONT
    ws[value_cell].number_format = fmt
    ws[value_cell].fill = PatternFill("solid", fgColor=XL_LIGHT)
    for cell in (label_cell, value_cell):
        ws[cell].border = BORDER
        ws[cell].alignment = Alignment(horizontal="center", vertical="center")

mat_header = 6
ws.cell(row=mat_header, column=1, value="学生ID")
for j, ch in enumerate(challenges, start=2):
    ws.cell(row=mat_header, column=j, value=ch)
ws.cell(row=mat_header, column=2 + len(challenges), value="个人完整率")
header(ws, mat_header, ["学生ID"] + challenges + ["个人完整率"])

mat_first = mat_header + 1
mat_last = mat_header + len(students)
rate_col = 2 + len(challenges)
for i, sid in enumerate(students):
    r = mat_first + i
    ws.cell(row=r, column=1, value=sid)
    for j, ch in enumerate(challenges, start=2):
        col_letter = get_column_letter(j)
        f = (
            f'=IF(COUNTIFS(时间线!$C${FIRST}:$C${LAST},$A{r},时间线!$E${FIRST}:$E${LAST},{col_letter}${mat_header},时间线!$F${FIRST}:$F${LAST},"complete")>0,"✅",'
            f'IF(COUNTIFS(时间线!$C${FIRST}:$C${LAST},$A{r},时间线!$E${FIRST}:$E${LAST},{col_letter}${mat_header},时间线!$F${FIRST}:$F${LAST},"partial")>0,"⚠️","❌"))'
        )
        ws.cell(row=r, column=j, value=f)
    ws.cell(row=r, column=rate_col, value=f'=IF(COUNTA(B{r}:{get_column_letter(rate_col-1)}{r})=0,"",COUNTIF(B{r}:{get_column_letter(rate_col-1)}{r},"✅")/COUNTA(B{r}:{get_column_letter(rate_col-1)}{r}))')
    ws.cell(row=r, column=rate_col).number_format = "0.0%"

style_body(ws, mat_first, mat_last, rate_col)
for r in range(mat_first, mat_last + 1):
    for c in range(1, rate_col + 1):
        ws.cell(row=r, column=c).alignment = Alignment(horizontal="center", vertical="center")

total_row = mat_last + 1
ws.cell(row=total_row, column=1, value="挑战完整率")
for j in range(2, rate_col):
    letter = get_column_letter(j)
    ws.cell(row=total_row, column=j, value=f'=IF(COUNTA({letter}{mat_first}:{letter}{mat_last})=0,"",COUNTIF({letter}{mat_first}:{letter}{mat_last},"✅")/COUNTA({letter}{mat_first}:{letter}{mat_last}))')
    ws.cell(row=total_row, column=j).number_format = "0.0%"
for c in range(1, rate_col + 1):
    cell = ws.cell(row=total_row, column=c)
    cell.fill = PatternFill("solid", fgColor=XL_DARK)
    cell.font = Font(name="微软雅黑", size=10, bold=True, color=XL_WHITE)
    cell.border = BORDER
    cell.alignment = Alignment(horizontal="center")

rng = f"B{mat_first}:{get_column_letter(rate_col-1)}{mat_last}"
ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"✅"'], fill=PatternFill("solid", fgColor=XL_GREEN_BG), font=Font(color=XL_GREEN_FG)))
ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"⚠️"'], fill=PatternFill("solid", fgColor=XL_YELLOW_BG), font=Font(color=XL_YELLOW_FG)))
ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"❌"'], fill=PatternFill("solid", fgColor=XL_RED_BG), font=Font(color=XL_RED_FG)))

chart = BarChart()
chart.type = "bar"
chart.style = 10
chart.title = "学生完整率"
chart.y_axis.title = "学生"
chart.x_axis.title = "完整率"
chart.height = 14
chart.width = 20
data = Reference(ws, min_col=rate_col, min_row=mat_header, max_row=mat_last)
cats = Reference(ws, min_col=1, min_row=mat_first, max_row=mat_last)
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
ws.add_chart(chart, f"{get_column_letter(rate_col+2)}{mat_header}")
set_widths(ws, {"A": 12, **{get_column_letter(j): 9 for j in range(2, rate_col)}, get_column_letter(rate_col): 14})
ws.freeze_panes = "B7"

# ---------------- 2. 按学生 ----------------
ws = wb.create_sheet("按学生")
cols = ["序号", "学生ID", "姓名", "挑战", "提交时间", "状态", "到位率", "缺失项", "已提交文件", "备注"]
header(ws, 1, cols)
ordered = sorted(records, key=lambda r: (r["student"]["student_id"], r["challenge"]))
for i, rec in enumerate(ordered, start=1):
    f = flat(rec)
    row = [i, f["student_id"], f["name"], f["challenge"], f["submitted_at"], f["status"], f["completeness"], f["missing"], f["present"], f["notes"]]
    for j, v in enumerate(row, start=1):
        ws.cell(row=i + 1, column=j, value=v)
    ws.cell(row=i + 1, column=7).number_format = "0%"
style_body(ws, FIRST, LAST, len(cols), {8, 9, 10})
ws.auto_filter.ref = f"A1:J{LAST}"
ws.freeze_panes = "B2"
ws.conditional_formatting.add(f"F{FIRST}:F{LAST}", CellIsRule(operator="equal", formula=['"complete"'], fill=PatternFill("solid", fgColor=XL_GREEN_BG), font=Font(color=XL_GREEN_FG)))
ws.conditional_formatting.add(f"F{FIRST}:F{LAST}", CellIsRule(operator="equal", formula=['"partial"'], fill=PatternFill("solid", fgColor=XL_YELLOW_BG), font=Font(color=XL_YELLOW_FG)))
ws.conditional_formatting.add(f"F{FIRST}:F{LAST}", CellIsRule(operator="equal", formula=['"missing"'], fill=PatternFill("solid", fgColor=XL_RED_BG), font=Font(color=XL_RED_FG)))
set_widths(ws, {"A": 8, "B": 11, "C": 9, "D": 10, "E": 22, "F": 11, "G": 10, "H": 26, "I": 42, "J": 34})

# ---------------- 3. 按挑战 ----------------
ws = wb.create_sheet("按挑战")
cols = ["挑战", "学生ID", "姓名", "提交时间", "状态", "到位率", "缺失项", "备注"]
header(ws, 1, cols)
ordered = sorted(records, key=lambda r: (r["challenge"], r["student"]["student_id"]))
for i, rec in enumerate(ordered, start=1):
    f = flat(rec)
    row = [f["challenge"], f["student_id"], f["name"], f["submitted_at"], f["status"], f["completeness"], f["missing"], f["notes"]]
    for j, v in enumerate(row, start=1):
        ws.cell(row=i + 1, column=j, value=v)
    ws.cell(row=i + 1, column=6).number_format = "0%"
style_body(ws, FIRST, LAST, len(cols), {7, 8})
ws.auto_filter.ref = f"A1:H{LAST}"
ws.freeze_panes = "B2"
set_widths(ws, {"A": 10, "B": 11, "C": 9, "D": 22, "E": 11, "F": 10, "G": 28, "H": 36})

# ---------------- 4. 时间线 ----------------
ws = wb.create_sheet("时间线")
cols = ["序号", "提交时间", "学生ID", "姓名", "挑战", "状态", "到位率", "缺失项", "已提交文件", "备注"]
header(ws, 1, cols)
ordered = sorted(records, key=lambda r: (r["submitted_at"] or "9999-12-31", r["student"]["student_id"]))
for i, rec in enumerate(ordered, start=1):
    f = flat(rec)
    row = [i, f["submitted_at"], f["student_id"], f["name"], f["challenge"], f["status"], f["completeness"], f["missing"], f["present"], f["notes"]]
    for j, v in enumerate(row, start=1):
        ws.cell(row=i + 1, column=j, value=v)
    ws.cell(row=i + 1, column=7).number_format = "0%"
style_body(ws, FIRST, LAST, len(cols), {8, 9, 10})
ws.auto_filter.ref = f"A1:J{LAST}"
ws.freeze_panes = "C2"
set_widths(ws, {"A": 8, "B": 24, "C": 11, "D": 9, "E": 10, "F": 11, "G": 10, "H": 26, "I": 42, "J": 34})

# ---------------- 5. 缺失项 ----------------
ws = wb.create_sheet("缺失项")
cols = ["学生ID", "姓名", "挑战", "状态", "缺失项", "已提交文件", "备注"]
header(ws, 1, cols)
missing_records = [r for r in records if r["missing"]]
for i, rec in enumerate(missing_records, start=1):
    f = flat(rec)
    row = [f["student_id"], f["name"], f["challenge"], f["status"], f["missing"], f["present"], f["notes"]]
    for j, v in enumerate(row, start=1):
        ws.cell(row=i + 1, column=j, value=v)
m_last = len(missing_records) + 1
style_body(ws, 2, m_last, len(cols), {5, 6, 7})
ws.auto_filter.ref = f"A1:G{m_last}"
ws.freeze_panes = "B2"
ws.conditional_formatting.add(f"A2:G{m_last}", FormulaRule(formula=['$D2="partial"'], fill=PatternFill("solid", fgColor=XL_YELLOW_BG)))
ws.conditional_formatting.add(f"A2:G{m_last}", FormulaRule(formula=['$D2="missing"'], fill=PatternFill("solid", fgColor=XL_RED_BG), font=Font(color=XL_RED_FG)))
ws.conditional_formatting.add(f"E2:E{m_last}", FormulaRule(formula=['ISNUMBER(SEARCH("AI日志",$E2))'], fill=PatternFill("solid", fgColor=XL_RED_BG), font=Font(bold=True, color=XL_RED_FG)))
set_widths(ws, {"A": 11, "B": 9, "C": 10, "D": 11, "E": 30, "F": 42, "G": 36})

wb.save(OUT)
print(f"saved {OUT} sheets={wb.sheetnames}")
