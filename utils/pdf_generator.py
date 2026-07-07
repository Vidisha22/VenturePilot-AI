"""
utils/pdf_generator.py
───────────────────────
Generates a professionally formatted PDF report of the Startup Blueprint
using the ReportLab library.

Layout
──────
  Cover Page
  → Table of Contents
  → Executive Summary
  → Business Summary & BMC
  → Market Analysis
  → Competitor Analysis & SWOT
  → Revenue Model & Growth Roadmap
  → Funding & Legal Advisory
  → Marketing Strategy
  → Investor Pitch
  → Startup Score Dashboard
  → Generation Statistics
  Each page: branded header bar, page number footer, confidentiality notice
"""

from __future__ import annotations

import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, TYPE_CHECKING

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from agents.orchestrator import StartupBlueprint

# ── ReportLab imports (graceful fallback) ────────────────────────────────────
try:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY, TA_RIGHT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm, mm
    from reportlab.platypus import (
        BaseDocTemplate,
        Frame,
        HRFlowable,
        NextPageTemplate,
        PageBreak,
        PageTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
        KeepTogether,
    )

    _RL_AVAILABLE = True
except ImportError:
    _RL_AVAILABLE = False
    logger.warning(
        "reportlab not installed. PDF generation disabled. "
        "Install via: pip install reportlab"
    )


# ── Brand colours ────────────────────────────────────────────────────────────
if _RL_AVAILABLE:
    BRAND_PRIMARY    = colors.HexColor("#1B4FD8")   # Deep blue
    BRAND_SECONDARY  = colors.HexColor("#5b21b6")   # Purple
    BRAND_ACCENT     = colors.HexColor("#0ea5e9")   # Sky blue
    BRAND_DARK       = colors.HexColor("#0F172A")   # Near-black
    BRAND_LIGHT      = colors.HexColor("#F8FAFC")   # Off-white
    BRAND_MUTED      = colors.HexColor("#64748B")   # Slate
    BRAND_SUCCESS    = colors.HexColor("#166534")   # Green
    BRAND_WARNING    = colors.HexColor("#92400e")   # Amber


# ────────────────────────────────────────────────────────────────────────────
# Page canvas callbacks – header and footer
# ────────────────────────────────────────────────────────────────────────────
def _draw_cover_background(canv, doc):
    """Render the full-bleed gradient cover page."""
    w, h = A4
    # Deep blue background
    canv.setFillColor(BRAND_PRIMARY)
    canv.rect(0, 0, w, h, fill=True, stroke=False)
    # Subtle diagonal accent strip
    canv.setFillColor(colors.HexColor("#142fa0"))
    canv.setStrokeColor(colors.HexColor("#142fa0"))
    canv.setLineWidth(0)
    # Right-side accent block
    canv.setFillColor(colors.HexColor("#0f246b"))
    canv.rect(w * 0.6, 0, w * 0.4, h, fill=True, stroke=False)
    # Bottom bar
    canv.setFillColor(BRAND_SECONDARY)
    canv.rect(0, 0, w, 0.8 * cm, fill=True, stroke=False)


def _draw_page_header_footer(canv, doc):
    """Draw header bar and footer for all body pages."""
    w, h = A4
    # Header bar
    canv.setFillColor(BRAND_PRIMARY)
    canv.rect(0, h - 1.1 * cm, w, 1.1 * cm, fill=True, stroke=False)
    # Header text – brand left, startup idea right
    canv.setFillColor(colors.white)
    canv.setFont("Helvetica-Bold", 8)
    canv.drawString(1.5 * cm, h - 0.75 * cm, "VenturePilot AI — Startup Blueprint Report")
    canv.setFont("Helvetica", 7.5)
    idea_text = _safe_str(getattr(doc, "blueprint_idea", ""))
    canv.drawRightString(w - 1.5 * cm, h - 0.75 * cm, idea_text)

    # Footer separator line
    canv.setStrokeColor(colors.HexColor("#E2E8F0"))
    canv.setLineWidth(0.5)
    canv.line(1.5 * cm, 1.45 * cm, w - 1.5 * cm, 1.45 * cm)

    # Footer text
    canv.setFillColor(BRAND_MUTED)
    canv.setFont("Helvetica", 7)
    gen_at = getattr(doc, "generated_at", "")
    canv.drawString(1.5 * cm, 0.85 * cm, f"Generated: {gen_at}   |   Confidential — For internal use only")
    canv.drawRightString(w - 1.5 * cm, 0.85 * cm, f"Page {doc.page}")


# ────────────────────────────────────────────────────────────────────────────
# Style factory
# ────────────────────────────────────────────────────────────────────────────
def _build_styles() -> dict:
    """Return a dict of named ParagraphStyles for the report."""
    styles = {
        # ── Cover ──
        "cover_brand": ParagraphStyle(
            "cover_brand",
            fontName="Helvetica-Bold",
            fontSize=12,
            textColor=colors.HexColor("#93c5fd"),
            leading=16,
            alignment=TA_CENTER,
            spaceAfter=8,
        ),
        "cover_title": ParagraphStyle(
            "cover_title",
            fontName="Helvetica-Bold",
            fontSize=36,
            textColor=colors.white,
            leading=44,
            alignment=TA_CENTER,
            spaceAfter=4,
        ),
        "cover_subtitle": ParagraphStyle(
            "cover_subtitle",
            fontName="Helvetica",
            fontSize=17,
            textColor=colors.HexColor("#bfdbfe"),
            leading=24,
            alignment=TA_CENTER,
            spaceAfter=20,
        ),
        "cover_meta_label": ParagraphStyle(
            "cover_meta_label",
            fontName="Helvetica-Bold",
            fontSize=9,
            textColor=colors.HexColor("#7dd3fc"),
            leading=13,
            alignment=TA_CENTER,
        ),
        "cover_meta_value": ParagraphStyle(
            "cover_meta_value",
            fontName="Helvetica",
            fontSize=11,
            textColor=colors.HexColor("#e0f2fe"),
            leading=16,
            alignment=TA_CENTER,
            spaceAfter=6,
        ),
        "cover_footer": ParagraphStyle(
            "cover_footer",
            fontName="Helvetica",
            fontSize=9,
            textColor=colors.HexColor("#94a3b8"),
            leading=13,
            alignment=TA_CENTER,
        ),
        # ── TOC ──
        "toc_title": ParagraphStyle(
            "toc_title",
            fontName="Helvetica-Bold",
            fontSize=22,
            textColor=BRAND_PRIMARY,
            leading=28,
            spaceAfter=12,
        ),
        "toc_heading": ParagraphStyle(
            "toc_heading",
            fontName="Helvetica-Bold",
            fontSize=11,
            textColor=BRAND_DARK,
            leading=18,
            leftIndent=12,
        ),
        "toc_item": ParagraphStyle(
            "toc_item",
            fontName="Helvetica",
            fontSize=10.5,
            textColor=BRAND_DARK,
            leading=18,
            leftIndent=26,
        ),
        # ── Section headers ──
        "section_header": ParagraphStyle(
            "section_header",
            fontName="Helvetica-Bold",
            fontSize=20,
            textColor=BRAND_PRIMARY,
            leading=26,
            spaceBefore=10,
            spaceAfter=4,
        ),
        "section_number": ParagraphStyle(
            "section_number",
            fontName="Helvetica-Bold",
            fontSize=10,
            textColor=BRAND_MUTED,
            leading=14,
            spaceAfter=2,
        ),
        # ── Body content ──
        "sub_header": ParagraphStyle(
            "sub_header",
            fontName="Helvetica-Bold",
            fontSize=12,
            textColor=BRAND_DARK,
            leading=17,
            spaceBefore=10,
            spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "body",
            fontName="Helvetica",
            fontSize=10,
            textColor=BRAND_DARK,
            leading=15.5,
            alignment=TA_JUSTIFY,
            spaceAfter=5,
        ),
        "bullet": ParagraphStyle(
            "bullet",
            fontName="Helvetica",
            fontSize=10,
            textColor=BRAND_DARK,
            leading=15.5,
            leftIndent=20,
            bulletIndent=8,
            bulletText="•",
            spaceAfter=3,
        ),
        # ── Executive Summary ──
        "exec_highlight": ParagraphStyle(
            "exec_highlight",
            fontName="Helvetica-Bold",
            fontSize=10.5,
            textColor=BRAND_PRIMARY,
            leading=15,
            spaceAfter=4,
        ),
        # ── Labels ──
        "label": ParagraphStyle(
            "label",
            fontName="Helvetica-Bold",
            fontSize=8,
            textColor=BRAND_MUTED,
            leading=12,
            spaceAfter=1,
        ),
        # ── Score ──
        "score_title": ParagraphStyle(
            "score_title",
            fontName="Helvetica-Bold",
            fontSize=14,
            textColor=BRAND_PRIMARY,
            leading=19,
            spaceAfter=4,
        ),
    }
    return styles


# ────────────────────────────────────────────────────────────────────────────
# Text → Flowables conversion
# ────────────────────────────────────────────────────────────────────────────
def _text_to_flowables(text: str, styles: dict) -> list:
    """
    Convert a markdown-ish text block to ReportLab Flowables.

    Supports:
      ### Heading   → sub_header style
      ## Heading    → sub_header with HR
      - / * / •    → bulleted paragraph
      | table |     → Table flowable
      **bold**      → <b>bold</b>
      *italic*      → <i>italic</i>
    """
    flowables = []
    lines = text.split("\n")
    i = 0

    while i < len(lines):
        raw     = lines[i]
        stripped = raw.strip()

        # Empty line → small vertical space
        if not stripped:
            flowables.append(Spacer(1, 4))
            i += 1
            continue

        # H3 heading (###)
        if stripped.startswith("### "):
            txt = _inline_fmt(stripped[4:].strip())
            flowables.append(Paragraph(txt, styles["sub_header"]))
            i += 1
            continue

        # H2 heading (##)
        if stripped.startswith("## "):
            txt = _inline_fmt(stripped[3:].strip())
            flowables.append(Spacer(1, 6))
            flowables.append(Paragraph(txt, styles["sub_header"]))
            flowables.append(HRFlowable(width="100%", thickness=0.4, color=colors.HexColor("#E2E8F0")))
            i += 1
            continue

        # H1 heading (#) – treat as sub_header
        if stripped.startswith("# "):
            txt = _inline_fmt(stripped[2:].strip())
            flowables.append(Spacer(1, 8))
            flowables.append(Paragraph(txt, styles["sub_header"]))
            i += 1
            continue

        # Bullet point
        if stripped.startswith(("- ", "* ", "• ")):
            txt = _inline_fmt(stripped[2:].strip())
            flowables.append(Paragraph(txt, styles["bullet"]))
            i += 1
            continue

        # Numbered list (e.g. "1. ", "2. ")
        if re.match(r"^\d+\.\s", stripped):
            txt = _inline_fmt(re.sub(r"^\d+\.\s", "", stripped))
            p_style = ParagraphStyle(
                "num_list", parent=styles["body"],
                leftIndent=20, firstLineIndent=-12,
            )
            flowables.append(Paragraph(txt, p_style))
            i += 1
            continue

        # Table row detection
        if stripped.startswith("|") and stripped.endswith("|"):
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            # Remove separator rows (|---|---|)
            data_rows = [r for r in table_lines if not re.match(r"^\|[-:\s|]+\|$", r)]
            if data_rows:
                table_data = []
                for row in data_rows:
                    cells = [c.strip() for c in row.strip("|").split("|")]
                    table_data.append(cells)
                if table_data:
                    col_count = max(len(row) for row in table_data)
                    table_data = [
                        row + [""] * (col_count - len(row)) for row in table_data
                    ]
                    col_width = (A4[0] - 3.5 * cm) / col_count
                    # Convert cells to Paragraphs
                    body_p   = ParagraphStyle("tbl_body",   fontName="Helvetica",      fontSize=8.5, leading=12)
                    header_p = ParagraphStyle("tbl_header", fontName="Helvetica-Bold", fontSize=8.5, leading=12, textColor=colors.white)
                    para_data = []
                    for ridx, row in enumerate(table_data):
                        prow = []
                        for cell in row:
                            p_s = header_p if ridx == 0 else body_p
                            prow.append(Paragraph(_inline_fmt(cell), p_s))
                        para_data.append(prow)

                    tbl = Table(para_data, colWidths=[col_width] * col_count, repeatRows=1)
                    tbl.setStyle(TableStyle([
                        ("BACKGROUND",    (0, 0), (-1, 0),  BRAND_PRIMARY),
                        ("FONTNAME",      (0, 0), (-1, 0),  "Helvetica-Bold"),
                        ("FONTSIZE",      (0, 0), (-1, -1), 8.5),
                        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, BRAND_LIGHT]),
                        ("GRID",          (0, 0), (-1, -1), 0.4, colors.HexColor("#E2E8F0")),
                        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
                        ("LEFTPADDING",   (0, 0), (-1, -1), 6),
                        ("RIGHTPADDING",  (0, 0), (-1, -1), 6),
                        ("TOPPADDING",    (0, 0), (-1, -1), 5),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                    ]))
                    flowables.append(Spacer(1, 6))
                    flowables.append(tbl)
                    flowables.append(Spacer(1, 6))
            continue

        # Plain paragraph
        txt = _safe_xml(_inline_fmt(stripped))
        flowables.append(Paragraph(txt, styles["body"]))
        i += 1

    return flowables


def _inline_fmt(text: str) -> str:
    """Convert markdown inline markers to ReportLab XML tags."""
    # Bold: **text**
    text = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", text)
    # Italic: *text* (but not inside bold)
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<i>\1</i>", text)
    return text


def _safe_xml(text: str) -> str:
    """Escape stray XML characters that are not part of ReportLab tags."""
    # Only escape < and & that are not part of recognised tags
    text = re.sub(r"&(?!amp;|lt;|gt;|nbsp;|#)", "&amp;", text)
    text = re.sub(r"<(?!/?(b|i|u|br|font|para|bullet))", "&lt;", text)
    return text


def _safe_str(text: str, max_len: int = 55) -> str:
    """Truncate and sanitise a string for use in page headers."""
    if len(text) > max_len:
        text = text[:max_len] + "…"
    return text


# ────────────────────────────────────────────────────────────────────────────
# Score bar helper (used on the score page)
# ────────────────────────────────────────────────────────────────────────────
def _score_bar_table(label: str, value: int, styles: dict) -> Table:
    """Return a compact score bar as a ReportLab Table."""
    bar_full_w = 10 * cm
    filled_w   = bar_full_w * (value / 100)
    empty_w    = bar_full_w - filled_w

    # Determine colour
    if value >= 70:
        bar_color = BRAND_SUCCESS
    elif value >= 45:
        bar_color = BRAND_PRIMARY
    else:
        bar_color = colors.HexColor("#991b1b")

    # Label cell
    lbl_para = Paragraph(label, styles["body"])

    # Score text
    pct_para = Paragraph(f"<b>{value}</b>/100", styles["body"])

    # Bar cells (filled + empty)
    filled_cell = " "
    empty_cell  = " "

    bar_data = [[lbl_para, pct_para, filled_cell, empty_cell]]
    bar_tbl = Table(
        bar_data,
        colWidths=[5.5 * cm, 1.5 * cm, filled_w + 0.001, max(0.001, empty_w)],
    )
    bar_tbl.setStyle(TableStyle([
        ("BACKGROUND", (2, 0), (2, 0), bar_color),
        ("BACKGROUND", (3, 0), (3, 0), colors.HexColor("#E5E7EB")),
        ("VALIGN",     (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (1, 0), 0),
        ("RIGHTPADDING", (0, 0), (1, 0), 4),
    ]))
    return bar_tbl


# ────────────────────────────────────────────────────────────────────────────
# Executive Summary builder
# ────────────────────────────────────────────────────────────────────────────
def _build_exec_summary(blueprint, styles: dict) -> list:
    """Return flowables for the Executive Summary page."""
    flowables: list = []

    flowables.append(Paragraph("Executive Summary", styles["section_header"]))
    flowables.append(HRFlowable(width="100%", thickness=2, color=BRAND_PRIMARY, spaceAfter=12))

    # Startup overview table
    meta_data = [
        ["Startup Idea",     _safe_str(blueprint.idea, 80)],
        ["Industry",         blueprint.industry],
        ["Target Audience",  blueprint.target_audience],
        ["Budget",           blueprint.budget],
        ["Market / Location", blueprint.location],
        ["Generated On",     blueprint.generated_at],
    ]
    meta_tbl = Table(meta_data, colWidths=[5 * cm, 12 * cm])
    meta_tbl.setStyle(TableStyle([
        ("FONTNAME",      (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME",      (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE",      (0, 0), (-1, -1), 9.5),
        ("ROWBACKGROUNDS",(0, 0), (-1, -1), [BRAND_LIGHT, colors.white]),
        ("GRID",          (0, 0), (-1, -1), 0.4, colors.HexColor("#E2E8F0")),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING",    (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING",   (0, 0), (-1, -1), 8),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 8),
    ]))
    flowables.append(meta_tbl)
    flowables.append(Spacer(1, 16))

    # What this blueprint contains
    flowables.append(Paragraph("What This Blueprint Contains", styles["sub_header"]))
    flowables.append(HRFlowable(width="100%", thickness=0.4, color=colors.HexColor("#E2E8F0"), spaceAfter=8))

    section_icons = {
        "Business Summary & BMC":         "1.",
        "Market Analysis":                 "2.",
        "Competitor Analysis & SWOT":      "3.",
        "Revenue Model & Growth Roadmap":  "4.",
        "Funding & Legal Advisory":        "5.",
        "Marketing Strategy":              "6.",
        "Investor Pitch":                  "7.",
    }
    section_descs = {
        "Business Summary & BMC":         "Executive summary, Business Model Canvas (9 blocks), UVP, and feasibility assessment.",
        "Market Analysis":                 "TAM/SAM/SOM market sizing, trends, customer personas, and geographic opportunity.",
        "Competitor Analysis & SWOT":      "Competitive landscape, SWOT matrix, positioning statement, and differentiation.",
        "Revenue Model & Growth Roadmap":  "Revenue streams, unit economics, 3-year projections, and growth phasing.",
        "Funding & Legal Advisory":        "Startup India/MSME schemes, DPIIT, MUDRA loans, legal structure, and compliance.",
        "Marketing Strategy":              "GTM plan, digital channels, content strategy, and 90-day launch playbook.",
        "Investor Pitch":                  "12-slide pitch deck narrative, elevator pitch, and investor Q&A preparation.",
    }

    for section_name in blueprint.sections.keys():
        num  = section_icons.get(section_name, "•")
        desc = section_descs.get(section_name, "")
        has_error = section_name in blueprint.errors
        status = "✗ (generation error)" if has_error else "✓"
        row_color = colors.HexColor("#fef2f2") if has_error else colors.white

        flowables.append(Paragraph(
            f"<b>{num} {section_name}</b> — {status}",
            styles["exec_highlight"],
        ))
        if desc:
            flowables.append(Paragraph(desc, styles["body"]))

    flowables.append(Spacer(1, 12))

    # Stats summary
    total_words = sum(len(v.split()) for v in blueprint.sections.values())
    rag_count   = len(blueprint.rag_used_by)
    err_count   = len(blueprint.errors)

    summary_data = [
        ["Sections Generated", f"{len(blueprint.sections) - err_count} / 7"],
        ["Total Words",         f"{total_words:,}"],
        ["Generation Time",     f"{blueprint.total_elapsed:.1f} seconds"],
        ["RAG-Enhanced Sections", str(rag_count)],
        ["Sections with Errors",  str(err_count)],
    ]
    s_tbl = Table(summary_data, colWidths=[6 * cm, 11 * cm])
    s_tbl.setStyle(TableStyle([
        ("FONTNAME",      (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME",      (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE",      (0, 0), (-1, -1), 9.5),
        ("BACKGROUND",    (0, 0), (-1, 0), BRAND_PRIMARY),
        ("TEXTCOLOR",     (0, 0), (-1, 0), colors.white),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [BRAND_LIGHT, colors.white]),
        ("GRID",          (0, 0), (-1, -1), 0.4, colors.HexColor("#E2E8F0")),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING",   (0, 0), (-1, -1), 8),
    ]))
    flowables.append(s_tbl)

    return flowables


# ────────────────────────────────────────────────────────────────────────────
# Score dashboard page builder
# ────────────────────────────────────────────────────────────────────────────
def _build_score_page(scores: dict, styles: dict) -> list:
    """Return flowables for the Startup Score Dashboard page."""
    flowables: list = []

    flowables.append(Paragraph("Startup Score Dashboard", styles["section_header"]))
    flowables.append(HRFlowable(width="100%", thickness=2, color=BRAND_PRIMARY, spaceAfter=12))

    overall = scores.get("overall", 72)
    grade   = "A" if overall >= 80 else "B" if overall >= 65 else "C" if overall >= 50 else "D"
    interp  = (
        "Excellent startup potential — strong across all dimensions."  if overall >= 80 else
        "Strong startup with good fundamentals and room for refinement." if overall >= 65 else
        "Moderate potential — address key gaps before seeking investment." if overall >= 50 else
        "Needs significant work on core fundamentals before launch."
    )

    # Overall score banner
    ov_data = [[
        Paragraph(f"<b>Overall Score: {overall}/100 — Grade {grade}</b>", styles["exec_highlight"]),
        Paragraph(interp, styles["body"]),
    ]]
    ov_tbl = Table(ov_data, colWidths=[5.5 * cm, 11.5 * cm])
    ov_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (0, 0), BRAND_PRIMARY),
        ("TEXTCOLOR",     (0, 0), (0, 0), colors.white),
        ("BACKGROUND",    (1, 0), (1, 0), BRAND_LIGHT),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",    (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LEFTPADDING",   (0, 0), (-1, -1), 10),
        ("GRID",          (0, 0), (-1, -1), 0.4, colors.HexColor("#E2E8F0")),
    ]))
    flowables.append(ov_tbl)
    flowables.append(Spacer(1, 20))

    # Individual score bars
    score_items = [
        ("💡 Innovation Score",     "innovation"),
        ("📊 Market Potential",     "market"),
        ("📈 Scalability",          "scalability"),
        ("💰 Revenue Model",        "revenue"),
        ("🏦 Investment Readiness", "investment"),
        ("⚠️ Risk Level (Higher = Lower Risk)", "risk"),
    ]
    flowables.append(Paragraph("Score Breakdown", styles["sub_header"]))
    flowables.append(HRFlowable(width="100%", thickness=0.4, color=colors.HexColor("#E2E8F0"), spaceAfter=8))

    for label, key in score_items:
        val = scores.get(key, 50)
        flowables.append(_score_bar_table(label, val, styles))
        flowables.append(Spacer(1, 4))

    flowables.append(Spacer(1, 16))
    flowables.append(Paragraph(
        "<i>Note: Scores are heuristically computed from blueprint content richness, "
        "keyword density, and industry signals. They are indicative only and not a "
        "substitute for professional due diligence.</i>",
        styles["body"],
    ))

    return flowables


# ────────────────────────────────────────────────────────────────────────────
# Public API
# ────────────────────────────────────────────────────────────────────────────
def generate_blueprint_pdf(
    blueprint: "StartupBlueprint",
    output_dir: str,
    filename: Optional[str] = None,
    scores: Optional[Dict[str, int]] = None,
) -> str:
    """
    Generate a professionally formatted PDF from a StartupBlueprint.

    Parameters
    ──────────
    blueprint   : Completed StartupBlueprint instance.
    output_dir  : Directory path for the output PDF.
    filename    : Optional filename (without path). Auto-generated if None.
    scores      : Optional startup scores dict from compute_startup_scores().

    Returns
    ───────
    Absolute path to the generated PDF.

    Raises
    ──────
    ImportError if ReportLab is not installed.
    RuntimeError on any PDF build error (wraps original exception).
    """
    if not _RL_AVAILABLE:
        raise ImportError(
            "reportlab is required for PDF generation. "
            "Run: pip install reportlab"
        )

    from utils.helpers import generate_report_filename, ensure_dir

    ensure_dir(output_dir)

    if not filename:
        filename = generate_report_filename(blueprint.idea)

    output_path = str(Path(output_dir) / filename)
    styles = _build_styles()

    # ── Document setup ───────────────────────────────────────────────────────
    doc = BaseDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=1.6 * cm,
        rightMargin=1.6 * cm,
        topMargin=1.8 * cm,
        bottomMargin=2.1 * cm,
        title=f"VenturePilot AI — {blueprint.idea[:60]}",
        author="VenturePilot AI",
        subject="Startup Blueprint Report",
    )

    # Attach metadata for header/footer use
    doc.blueprint_idea = _safe_str(blueprint.idea, 50)
    doc.generated_at   = blueprint.generated_at or datetime.now().strftime("%Y-%m-%d %H:%M")

    w, h = A4

    # Cover page template (full bleed, no header/footer)
    cover_frame    = Frame(0, 0, w, h, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    cover_template = PageTemplate(id="Cover", frames=[cover_frame], onPage=_draw_cover_background)

    # Standard body template
    body_frame    = Frame(1.6 * cm, 2.1 * cm, w - 3.2 * cm, h - 4.2 * cm, id="body")
    body_template = PageTemplate(id="Body", frames=[body_frame], onPage=_draw_page_header_footer)

    doc.addPageTemplates([cover_template, body_template])

    # ── Story ────────────────────────────────────────────────────────────────
    story = []

    # ╔══════════════════════════════════════════╗
    # ║             COVER PAGE                   ║
    # ╚══════════════════════════════════════════╝
    story.append(Spacer(1, 4.5 * cm))
    story.append(Paragraph("🚀 VenturePilot AI", styles["cover_brand"]))
    story.append(Spacer(1, 0.6 * cm))
    story.append(Paragraph("Startup Blueprint", styles["cover_title"]))
    story.append(Paragraph("Report", styles["cover_subtitle"]))
    story.append(Spacer(1, 0.6 * cm))

    # White divider
    story.append(HRFlowable(
        width="50%", thickness=2, color=colors.white,
        hAlign="CENTER", spaceAfter=24,
    ))

    # Startup metadata on cover
    cover_meta = [
        ["STARTUP IDEA",      blueprint.idea],
        ["INDUSTRY",          blueprint.industry],
        ["TARGET AUDIENCE",   blueprint.target_audience],
        ["BUDGET",            blueprint.budget],
        ["LOCATION",          blueprint.location],
    ]
    for lbl, val in cover_meta:
        story.append(Paragraph(lbl, styles["cover_meta_label"]))
        story.append(Paragraph(_safe_str(val, 80), styles["cover_meta_value"]))

    story.append(Spacer(1, 1.5 * cm))
    gen_text = f"Generated on {doc.generated_at}   |   Powered by IBM Granite · watsonx.ai"
    story.append(Paragraph(gen_text, styles["cover_footer"]))

    # Switch to body template
    story.append(NextPageTemplate("Body"))
    story.append(PageBreak())

    # ╔══════════════════════════════════════════╗
    # ║         TABLE OF CONTENTS                ║
    # ╚══════════════════════════════════════════╝
    story.append(Paragraph("Table of Contents", styles["toc_title"]))
    story.append(HRFlowable(width="100%", thickness=2, color=BRAND_PRIMARY, spaceAfter=14))

    toc_entries = [
        ("Executive Summary",           True),
        *[(name, False) for name in blueprint.sections.keys()],
        ("Startup Score Dashboard",     True),
        ("Generation Statistics",       True),
    ]
    for idx, (entry, is_heading) in enumerate(toc_entries, 1):
        toc_style = styles["toc_heading"] if is_heading else styles["toc_item"]
        prefix    = f"{idx}." if is_heading else f"   {idx}."
        story.append(Paragraph(f"{prefix}  {entry}", toc_style))

    story.append(PageBreak())

    # ╔══════════════════════════════════════════╗
    # ║         EXECUTIVE SUMMARY                ║
    # ╚══════════════════════════════════════════╝
    story.extend(_build_exec_summary(blueprint, styles))
    story.append(PageBreak())

    # ╔══════════════════════════════════════════╗
    # ║         AGENT SECTIONS (×7)              ║
    # ╚══════════════════════════════════════════╝
    section_icons_map = {
        "Business Summary & BMC":         "💡",
        "Market Analysis":                 "📊",
        "Competitor Analysis & SWOT":      "⚔️",
        "Revenue Model & Growth Roadmap":  "💰",
        "Funding & Legal Advisory":        "🏦",
        "Marketing Strategy":              "📣",
        "Investor Pitch":                  "🎯",
    }

    for sec_idx, (section_name, content) in enumerate(blueprint.sections.items(), 1):
        icon = section_icons_map.get(section_name, "•")
        rag_note = "  [RAG-Enhanced]" if section_name in blueprint.rag_used_by else ""
        elapsed  = blueprint.agent_timings.get(section_name, 0.0)

        # Section header block
        story.append(Paragraph(
            f"Section {sec_idx}",
            styles["section_number"],
        ))
        story.append(Paragraph(
            f"{icon} {section_name}{rag_note}",
            styles["section_header"],
        ))
        story.append(HRFlowable(
            width="100%", thickness=2, color=BRAND_PRIMARY, spaceAfter=10,
        ))
        story.append(Paragraph(
            f"<i>Generated in {elapsed:.1f}s</i>",
            styles["label"],
        ))
        story.append(Spacer(1, 6))

        # Section content
        if section_name in blueprint.errors:
            story.append(Paragraph(
                f"<b>⚠️ This section could not be generated.</b><br/>"
                f"Error: {blueprint.errors[section_name]}",
                styles["body"],
            ))
        else:
            story.extend(_text_to_flowables(content, styles))

        story.append(PageBreak())

    # ╔══════════════════════════════════════════╗
    # ║       STARTUP SCORE DASHBOARD            ║
    # ╚══════════════════════════════════════════╝
    if scores:
        story.extend(_build_score_page(scores, styles))
        story.append(PageBreak())

    # ╔══════════════════════════════════════════╗
    # ║       GENERATION STATISTICS              ║
    # ╚══════════════════════════════════════════╝
    story.append(Paragraph("Generation Statistics", styles["section_header"]))
    story.append(HRFlowable(width="100%", thickness=2, color=BRAND_PRIMARY, spaceAfter=12))

    stats_header = [["Section", "Time (s)", "RAG Used", "Words"]]
    stats_rows   = []
    for section, elapsed_s in blueprint.agent_timings.items():
        rag     = "✓" if section in blueprint.rag_used_by else "—"
        wc_sec  = len(blueprint.sections.get(section, "").split())
        stats_rows.append([section, f"{elapsed_s:.1f}s", rag, f"{wc_sec:,}"])

    total_wc    = sum(len(v.split()) for v in blueprint.sections.values())
    stats_rows.append(["TOTAL", f"{blueprint.total_elapsed:.1f}s", "", f"{total_wc:,}"])

    stats_data = stats_header + stats_rows
    stats_tbl  = Table(stats_data, colWidths=[9.5 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm])
    stats_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), BRAND_PRIMARY),
        ("TEXTCOLOR",     (0, 0), (-1, 0), colors.white),
        ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME",      (0, -1), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 9),
        ("BACKGROUND",    (0, -1), (-1, -1), BRAND_LIGHT),
        ("ROWBACKGROUNDS",(0, 1), (-1, -2), [colors.white, BRAND_LIGHT]),
        ("GRID",          (0, 0), (-1, -1), 0.4, colors.HexColor("#E2E8F0")),
        ("TOPPADDING",    (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING",   (0, 0), (-1, -1), 8),
    ]))
    story.append(stats_tbl)
    story.append(Spacer(1, 20))

    # Final disclaimer
    story.append(Paragraph(
        "<b>Disclaimer:</b> This report has been auto-generated by VenturePilot AI using IBM Granite "
        "on IBM watsonx.ai. It is intended for informational and planning purposes only. "
        "It does not constitute financial, legal, or investment advice. "
        "Always consult qualified professionals before making business decisions.",
        styles["body"],
    ))

    # ── Build PDF ────────────────────────────────────────────────────────────
    try:
        doc.build(story)
    except Exception as exc:
        logger.error("[PDFGenerator] Build failed: %s", exc)
        raise RuntimeError(f"PDF build failed: {exc}") from exc

    logger.info("[PDFGenerator] Saved to: %s", output_path)
    return output_path
