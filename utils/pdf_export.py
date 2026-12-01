"""PDF generation utilities using fpdf2."""
from __future__ import annotations

import datetime
import io
from typing import Any

import pandas as pd
from fpdf import FPDF

_DISCLAIMER = (
    "Los atributos son estimaciones documentadas, no mediciones directas. "
    "Este informe tiene fines educativos y de análisis."
)


class _BasePDF(FPDF):
    def header(self) -> None:
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(0, 166, 82)
        self.cell(0, 10, "Ciencia del Futbolista Pro", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(200, 200, 200)
        self.set_font("Helvetica", "", 9)
        self.cell(0, 6, f"Generado el {datetime.date.today().isoformat()}", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def footer(self) -> None:
        self.set_y(-18)
        self.set_font("Helvetica", "I", 7)
        self.set_text_color(150, 150, 150)
        self.multi_cell(0, 4, _DISCLAIMER, align="C")


def generate_player_pdf(
    player_name: str,
    position: str,
    attributes_dict: dict[str, Any],
    recommendations_list: list[dict[str, str]],
) -> bytes:
    """Return a PDF report for a single player as bytes."""
    pdf = _BasePDF()
    pdf.add_page()

    # ── Player heading ──
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(250, 250, 250)
    pdf.cell(0, 10, player_name, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(180, 180, 180)
    pdf.cell(0, 7, f"Posición: {position}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # ── Attribute table ──
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(0, 166, 82)
    pdf.cell(0, 8, "Atributos", new_x="LMARGIN", new_y="NEXT")

    headers = ["Atributo", "Valor", "Ideal", "Delta"]
    col_w = [60, 35, 35, 35]
    pdf.set_fill_color(30, 30, 40)
    pdf.set_text_color(200, 200, 200)
    pdf.set_font("Helvetica", "B", 9)
    for h, w in zip(headers, col_w):
        pdf.cell(w, 7, h, border=1, fill=True)
    pdf.ln()

    pdf.set_font("Helvetica", "", 9)
    for attr, val in attributes_dict.items():
        ideal = val.get("ideal", "-")
        current = val.get("current", val) if isinstance(val, dict) else val
        if isinstance(ideal, (int, float)) and isinstance(current, (int, float)):
            delta = current - ideal
            delta_str = f"{delta:+.0f}"
        else:
            delta_str = "-"
            ideal = "-"
            current = val
        pdf.set_text_color(230, 230, 230)
        pdf.cell(col_w[0], 6, str(attr).capitalize(), border=1)
        pdf.cell(col_w[1], 6, str(current), border=1)
        pdf.cell(col_w[2], 6, str(ideal), border=1)
        pdf.set_text_color(240, 192, 64 if delta_str != "-" and float(delta_str) < 0 else 230)
        pdf.cell(col_w[3], 6, delta_str, border=1)
        pdf.ln()
        pdf.set_text_color(230, 230, 230)

    pdf.ln(4)

    # ── Recommendations ──
    if recommendations_list:
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(0, 166, 82)
        pdf.cell(0, 8, "Ejercicios recomendados", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(220, 220, 220)
        for rec in recommendations_list:
            pdf.set_font("Helvetica", "B", 9)
            pdf.set_text_color(240, 192, 64)
            pdf.cell(0, 6, f"  • {rec.get('name', '')}", new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(200, 200, 200)
            pdf.multi_cell(0, 5, f"    {rec.get('desc', '')}")
            pdf.ln(1)

    return bytes(pdf.output())


def generate_team_pdf(
    team_name: str,
    players_df: pd.DataFrame,
    gaps_df: pd.DataFrame,
) -> bytes:
    """Return a PDF team overview as bytes."""
    pdf = _BasePDF()
    pdf.add_page()

    # ── Team heading ──
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(250, 250, 250)
    pdf.cell(0, 10, team_name, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(180, 180, 180)
    pdf.cell(0, 7, f"Fecha: {datetime.date.today().isoformat()}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # ── Player table ──
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(0, 166, 82)
    pdf.cell(0, 8, "Plantilla", new_x="LMARGIN", new_y="NEXT")

    display_cols = ["nombre", "posicion", "velocidad", "resistencia", "fuerza", "agilidad", "tecnica"]
    display_cols = [c for c in display_cols if c in players_df.columns]
    col_w_map = {"nombre": 48, "posicion": 18}
    default_w = max(5, int((190 - 48 - 18) / max(1, len(display_cols) - 2)))

    pdf.set_fill_color(30, 30, 40)
    pdf.set_text_color(200, 200, 200)
    pdf.set_font("Helvetica", "B", 8)
    for col in display_cols:
        w = col_w_map.get(col, default_w)
        pdf.cell(w, 6, col[:12], border=1, fill=True)
    pdf.ln()

    pdf.set_font("Helvetica", "", 8)
    for _, row in players_df[display_cols].iterrows():
        pdf.set_text_color(230, 230, 230)
        for col in display_cols:
            w = col_w_map.get(col, default_w)
            val = str(row[col])[:12]
            pdf.cell(w, 5, val, border=1)
        pdf.ln()

    pdf.ln(4)

    # ── Gap analysis ──
    if not gaps_df.empty:
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(0, 166, 82)
        pdf.cell(0, 8, "Análisis de brechas", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(220, 220, 220)

        gap_cols = list(gaps_df.columns)
        gap_w = max(5, int(190 / max(1, len(gap_cols))))
        pdf.set_fill_color(30, 30, 40)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(200, 200, 200)
        for col in gap_cols:
            pdf.cell(gap_w, 6, str(col)[:14], border=1, fill=True)
        pdf.ln()

        pdf.set_font("Helvetica", "", 8)
        for _, row in gaps_df.iterrows():
            pdf.set_text_color(230, 230, 230)
            for col in gap_cols:
                val = str(row[col])[:14]
                pdf.cell(gap_w, 5, val, border=1)
            pdf.ln()

    return bytes(pdf.output())
