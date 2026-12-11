"""Build live-formula Excel model: cost_benefit_model.xlsx."""

from pathlib import Path
import sys

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analysis.calc import DEFAULT_QUERY_TYPES

OUT_PATH = Path(__file__).resolve().parent.parent / "cost_benefit_model.xlsx"

HEADER_FILL = PatternFill("solid", fgColor="1E3A8A")
SUBHEADER_FILL = PatternFill("solid", fgColor="DBEAFE")
INPUT_FILL = PatternFill("solid", fgColor="FEF9C3")
HIGHLIGHT_FILL = PatternFill("solid", fgColor="DCFCE7")
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
BOLD_FONT = Font(name="Calibri", size=11, bold=True, color="0F172A")
REG_FONT = Font(name="Calibri", size=11, color="0F172A")
THIN_SIDE = Side(style="thin", color="CBD5E1")
BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)

INR_FMT = '"Rs. "#,##0'
INR_DEC_FMT = '"Rs. "#,##0.00'
INR_3_FMT = '"Rs. "#,##0.000'
PCT_FMT = "0.00%"
SEC_FMT = '0.000" s"'


def _style_header(ws, row: int, ncols: int):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER


def _autofit(ws):
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = 0
        for cell in col:
            val = str(cell.value or "")
            if val.startswith("="):
                val = "1234567890"
            max_len = max(max_len, len(val))
        ws.column_dimensions[col_letter].width = min(max(max_len + 4, 12), 38)


def build_excel():
    wb = openpyxl.Workbook()

    # 1. Inputs Sheet
    ws_in = wb.active
    ws_in.title = "Inputs"
    ws_in["A1"] = "Pragati Expo Exhibitor Services — Editable Model Inputs (Yellow = Editable)"
    ws_in["A1"].font = Font(name="Calibri", size=13, bold=True, color="1E3A8A")

    headers = [
        "Query Type", "Share", "Classic Acc", "Agentic Acc",
        "Extra LLM Calls", "Classic Latency (s)", "Agentic Latency (s)",
    ]
    for c, h in enumerate(headers, 1):
        ws_in.cell(row=3, column=c, value=h)
    _style_header(ws_in, 3, len(headers))

    for i, qt in enumerate(DEFAULT_QUERY_TYPES, start=4):
        vals = [
            qt.name, qt.share, qt.classic_acc, qt.agentic_acc,
            qt.extra_llm_calls, qt.classic_latency_s, qt.agentic_latency_s,
        ]
        for c, v in enumerate(vals, 1):
            cell = ws_in.cell(row=i, column=c, value=v)
            cell.font = REG_FONT
            cell.border = BORDER
            if c > 1:
                cell.fill = INPUT_FILL
            if c in (2, 3, 4):
                cell.number_format = PCT_FMT
            elif c in (6, 7):
                cell.number_format = '0.0" s"'

    ws_in.cell(row=9, column=1, value="Total Share").font = BOLD_FONT
    ws_in.cell(row=9, column=2, value="=SUM(B4:B8)").number_format = PCT_FMT
    ws_in.cell(row=9, column=2).font = BOLD_FONT

    cost_rows = [
        ("Classic base cost per query (Rs.)", 0.40, INR_DEC_FMT),
        ("Extra LLM call cost (Rs.)", 0.25, INR_DEC_FMT),
        ("Fair-month query volume", 60000, "#,##0"),
        ("Staff escalation cost per wrong query (Rs.)", 30.0, INR_DEC_FMT),
        ("Router cost per query (Rs.)", 0.25, INR_DEC_FMT),
        ("Router latency (s)", 0.50, '0.00" s"'),
        ("Polite decline accuracy (Variant A)", 0.85, PCT_FMT),
        ("Polite decline latency (s)", 2.50, '0.00" s"'),
        ("Polite decline cost per query (Rs.)", 0.40, INR_DEC_FMT),
    ]
    ws_in["A11"] = "Cost & Routing Parameters"
    ws_in["A11"].font = BOLD_FONT
    for idx, (label, val, fmt) in enumerate(cost_rows, start=12):
        ws_in.cell(row=idx, column=1, value=label).font = REG_FONT
        ws_in.cell(row=idx, column=1).border = BORDER
        c = ws_in.cell(row=idx, column=2, value=val)
        c.fill = INPUT_FILL
        c.font = BOLD_FONT
        c.border = BORDER
        c.number_format = fmt

    # 2. Weighted Comparison
    ws_wc = wb.create_sheet("Weighted Comparison")
    ws_wc["A1"] = "Task 123.2 — Overall Weighted Comparison (Classic vs Agentic)"
    ws_wc["A1"].font = Font(name="Calibri", size=13, bold=True, color="1E3A8A")
    wc_headers = ["Metric", "Classic RAG", "Agentic RAG", "Difference (Agentic - Classic)"]
    for c, h in enumerate(wc_headers, 1):
        ws_wc.cell(row=3, column=c, value=h)
    _style_header(ws_wc, 3, 4)

    wc_rows = [
        ("Weighted Accuracy", "=SUMPRODUCT(Inputs!B4:B8,Inputs!C4:C8)", "=SUMPRODUCT(Inputs!B4:B8,Inputs!D4:D8)", "=C4-B4", PCT_FMT),
        ("Weighted Latency (s)", "=SUMPRODUCT(Inputs!B4:B8,Inputs!F4:F8)", "=SUMPRODUCT(Inputs!B4:B8,Inputs!G4:G8)", "=C5-B5", SEC_FMT),
        ("Average Extra LLM Calls", 0, "=SUMPRODUCT(Inputs!B4:B8,Inputs!E4:E8)", "=C6-B6", "0.00"),
        ("Generation Cost per Query", "=Inputs!B12", "=Inputs!B12+Inputs!B13*C6", "=C7-B7", INR_3_FMT),
    ]
    for r_idx, (m, f_cl, f_ag, f_diff, fmt) in enumerate(wc_rows, start=4):
        ws_wc.cell(row=r_idx, column=1, value=m).font = BOLD_FONT
        for c_idx, val in enumerate([f_cl, f_ag, f_diff], start=2):
            cell = ws_wc.cell(row=r_idx, column=c_idx, value=val)
            cell.number_format = fmt
            cell.font = REG_FONT
            cell.border = BORDER
        ws_wc.cell(row=r_idx, column=1).border = BORDER

    # 3. Monthly Cost
    ws_mc = wb.create_sheet("Monthly Cost")
    ws_mc["A1"] = "Task 123.2 — Monthly Cost Model (60,000 Queries)"
    ws_mc["A1"].font = Font(name="Calibri", size=13, bold=True, color="1E3A8A")
    for c, h in enumerate(["Cost / Volume Line Item", "Classic RAG", "Agentic RAG", "Saving (Classic - Agentic)"], 1):
        ws_mc.cell(row=3, column=c, value=h)
    _style_header(ws_mc, 3, 4)

    mc_rows = [
        ("Monthly Query Volume", "=Inputs!B14", "=Inputs!B14", "=B4-C4", "#,##0"),
        ("Generation Cost / Month", "=B4*'Weighted Comparison'!B7", "=C4*'Weighted Comparison'!C7", "=B5-C5", INR_FMT),
        ("Wrong / Unanswered Queries", "=ROUND(B4*(1-'Weighted Comparison'!B4),0)", "=ROUND(C4*(1-'Weighted Comparison'!C4),0)", "=B6-C6", "#,##0"),
        ("Human Escalation Cost / Month", "=B6*Inputs!B15", "=C6*Inputs!B15", "=B7-C7", INR_FMT),
        ("Total Monthly Cost", "=B5+B7", "=C5+C7", "=B8-C8", INR_FMT),
    ]
    for r_idx, (m, f_cl, f_ag, f_sav, fmt) in enumerate(mc_rows, start=4):
        ws_mc.cell(row=r_idx, column=1, value=m).font = BOLD_FONT
        ws_mc.cell(row=r_idx, column=1).border = BORDER
        for c_idx, val in enumerate([f_cl, f_ag, f_sav], start=2):
            cell = ws_mc.cell(row=r_idx, column=c_idx, value=val)
            cell.number_format = fmt
            cell.font = BOLD_FONT if r_idx == 8 else REG_FONT
            cell.border = BORDER
            if r_idx == 8:
                cell.fill = HIGHLIGHT_FILL

    # 4. Gain Analysis
    ws_ga = wb.create_sheet("Gain Analysis")
    ws_ga["A1"] = "Task 123.3 — Per-Query-Type Accuracy Gain & Net Value"
    ws_ga["A1"].font = Font(name="Calibri", size=13, bold=True, color="1E3A8A")
    ga_headers = [
        "Query Type", "Share", "Gain (pp)", "Weighted Gain (pp)",
        "Extra LLM Cost / q", "Escalation Saved / q", "Net Value / q", "Latency Added (s)",
    ]
    for c, h in enumerate(ga_headers, 1):
        ws_ga.cell(row=3, column=c, value=h)
    _style_header(ws_ga, 3, len(ga_headers))

    for i in range(4, 9):
        ws_ga.cell(row=i, column=1, value=f"=Inputs!A{i}")
        ws_ga.cell(row=i, column=2, value=f"=Inputs!B{i}").number_format = PCT_FMT
        ws_ga.cell(row=i, column=3, value=f"=(Inputs!D{i}-Inputs!C{i})*100").number_format = "0.0"
        ws_ga.cell(row=i, column=4, value=f"=B{i}*C{i}").number_format = "0.00"
        ws_ga.cell(row=i, column=5, value=f"=Inputs!E{i}*Inputs!$B$13").number_format = INR_DEC_FMT
        ws_ga.cell(row=i, column=6, value=f"=(Inputs!D{i}-Inputs!C{i})*Inputs!$B$15").number_format = INR_DEC_FMT
        ws_ga.cell(row=i, column=7, value=f"=F{i}-E{i}").number_format = INR_DEC_FMT
        ws_ga.cell(row=i, column=8, value=f"=Inputs!G{i}-Inputs!F{i}").number_format = '0.0" s"'
        for c in range(1, 9):
            ws_ga.cell(row=i, column=c).border = BORDER
            ws_ga.cell(row=i, column=c).font = REG_FONT

    # 5. Selective Design
    ws_sd = wb.create_sheet("Selective Design")
    ws_sd["A1"] = "Task 123.4 — Selective Hybrid Designs (Variant A & Variant B)"
    ws_sd["A1"].font = Font(name="Calibri", size=13, bold=True, color="1E3A8A")
    sd_headers = [
        "Design Option", "Weighted Acc", "Avg Latency (s)", "Gen Cost / q",
        "Monthly Gen Cost", "Wrong Queries", "Monthly Escalation", "Total Monthly Cost",
    ]
    for c, h in enumerate(sd_headers, 1):
        ws_sd.cell(row=3, column=c, value=h)
    _style_header(ws_sd, 3, len(sd_headers))

    # Row 4: Classic, Row 5: Full Agentic, Row 6: Var A Primary, Row 7: Var A Alt, Row 8: Var B No Router, Row 9: Var B With Router
    var_a_acc = "=Inputs!B4*Inputs!C4 + Inputs!B5*Inputs!D5 + Inputs!B6*Inputs!D6 + Inputs!B7*Inputs!D7 + Inputs!B8*Inputs!B18"
    var_b_acc = "=Inputs!B4*Inputs!C4 + Inputs!B5*Inputs!D5 + Inputs!B6*Inputs!D6 + Inputs!B7*Inputs!D7 + Inputs!B8*Inputs!D8"
    var_a_lat_base = "=Inputs!B4*Inputs!F4 + Inputs!B5*Inputs!G5 + Inputs!B6*Inputs!G6 + Inputs!B7*Inputs!G7 + Inputs!B8*Inputs!B19"
    var_b_lat_base = "=Inputs!B4*Inputs!F4 + Inputs!B5*Inputs!G5 + Inputs!B6*Inputs!G6 + Inputs!B7*Inputs!G7 + Inputs!B8*Inputs!G8"
    var_a_cost_base = "=Inputs!B4*Inputs!B12 + Inputs!B5*(Inputs!B12+Inputs!E5*Inputs!B13) + Inputs!B6*(Inputs!B12+Inputs!E6*Inputs!B13) + Inputs!B7*(Inputs!B12+Inputs!E7*Inputs!B13) + Inputs!B8*Inputs!B20"
    var_b_cost_base = "=Inputs!B4*Inputs!B12 + Inputs!B5*(Inputs!B12+Inputs!E5*Inputs!B13) + Inputs!B6*(Inputs!B12+Inputs!E6*Inputs!B13) + Inputs!B7*(Inputs!B12+Inputs!E7*Inputs!B13) + Inputs!B8*(Inputs!B12+Inputs!E8*Inputs!B13)"

    sd_defs = [
        ("Classic RAG (Baseline)", "='Weighted Comparison'!B4", "='Weighted Comparison'!B5", "='Weighted Comparison'!B7"),
        ("Full Agentic RAG", "='Weighted Comparison'!C4", "='Weighted Comparison'!C5", "='Weighted Comparison'!C7"),
        ("Variant A (Primary: router fee on all)", var_a_acc, f"{var_a_lat_base}+Inputs!B17", f"{var_a_cost_base}+Inputs!B16"),
        ("Variant A (Alt: no separate router fee)", var_a_acc, var_a_lat_base, var_a_cost_base),
        ("Variant B (No separate router fee)", var_b_acc, var_b_lat_base, var_b_cost_base),
        ("Variant B (With separate router fee)", var_b_acc, f"{var_b_lat_base}+Inputs!B17", f"{var_b_cost_base}+Inputs!B16"),
    ]
    for idx, (name, f_acc, f_lat, f_cq) in enumerate(sd_defs, start=4):
        ws_sd.cell(row=idx, column=1, value=name).font = BOLD_FONT
        ws_sd.cell(row=idx, column=2, value=f_acc).number_format = PCT_FMT
        ws_sd.cell(row=idx, column=3, value=f_lat).number_format = SEC_FMT
        ws_sd.cell(row=idx, column=4, value=f_cq).number_format = INR_3_FMT
        ws_sd.cell(row=idx, column=5, value=f"=Inputs!$B$14*D{idx}").number_format = INR_FMT
        ws_sd.cell(row=idx, column=6, value=f"=ROUND(Inputs!$B$14*(1-B{idx}),0)").number_format = "#,##0"
        ws_sd.cell(row=idx, column=7, value=f"=F{idx}*Inputs!$B$15").number_format = INR_FMT
        ws_sd.cell(row=idx, column=8, value=f"=E{idx}+G{idx}").number_format = INR_FMT
        for c in range(1, 9):
            ws_sd.cell(row=idx, column=c).border = BORDER
            if c > 1:
                ws_sd.cell(row=idx, column=c).font = REG_FONT

    # 6. Sensitivity
    ws_sens = wb.create_sheet("Sensitivity")
    ws_sens["A1"] = "Router Latency Sensitivity (Variant A) & Escalation Cost Sensitivity"
    ws_sens["A1"].font = Font(name="Calibri", size=13, bold=True, color="1E3A8A")
    for c, h in enumerate(["Router Latency Assumption", "Variant A Avg Latency (s)"], 1):
        ws_sens.cell(row=3, column=c, value=h)
    _style_header(ws_sens, 3, 2)
    for idx, (lbl, add_s) in enumerate([("0.0 s (Negligible)", 0.0), ("0.5 s (Base)", 0.5), ("1.0 s (Slow Router)", 1.0)], start=4):
        ws_sens.cell(row=idx, column=1, value=lbl).border = BORDER
        c = ws_sens.cell(row=idx, column=2, value=f"='Selective Design'!C7+{add_s}")
        c.number_format = SEC_FMT
        c.border = BORDER

    # 7. Charts Sheet
    ws_ch = wb.create_sheet("Charts")
    ws_ch["A1"] = "Visual Comparison Charts (Linked to Selective Design)"
    ws_ch["A1"].font = Font(name="Calibri", size=13, bold=True, color="1E3A8A")

    chart = BarChart()
    chart.type = "col"
    chart.title = "Total Monthly Cost by Architecture (Rs.)"
    chart.y_axis.title = "Monthly Cost (Rs.)"
    data = Reference(ws_sd, min_col=8, min_row=3, max_row=9)
    cats = Reference(ws_sd, min_col=1, min_row=4, max_row=9)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    chart.width = 18
    chart.height = 10
    ws_ch.add_chart(chart, "A3")

    for ws in wb.worksheets:
        _autofit(ws)

    wb.save(OUT_PATH)
    print(f"Saved live-formula Excel model to {OUT_PATH}")


if __name__ == "__main__":
    build_excel()
