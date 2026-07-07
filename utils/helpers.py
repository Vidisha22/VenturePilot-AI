"""
utils/helpers.py
─────────────────
General-purpose utility functions for VenturePilot AI.

Includes:
  • Input validation
  • Text formatting helpers
  • Timing and logging setup
  • File management utilities
"""

from __future__ import annotations

import logging
import os
import re
import time
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# ────────────────────────────────────────────────────────────────────────────
# Logging Setup
# ────────────────────────────────────────────────────────────────────────────
def setup_logging(level: str = "INFO") -> None:
    """Configure root logger with a clean formatter."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s – %(message)s",
        datefmt="%H:%M:%S",
    )


# ────────────────────────────────────────────────────────────────────────────
# Input Validation
# ────────────────────────────────────────────────────────────────────────────
def validate_startup_inputs(inputs: Dict[str, str]) -> Tuple[bool, List[str]]:
    """
    Validate mandatory startup input fields.

    Returns
    ───────
    (is_valid, list_of_error_messages)
    """
    errors: List[str] = []
    required = {
        "idea": "Startup Idea",
        "industry": "Industry",
        "target_audience": "Target Audience",
        "budget": "Budget",
        "location": "Location",
    }

    for field, label in required.items():
        value = inputs.get(field, "").strip()
        if not value:
            errors.append(f"{label} is required.")
        elif len(value) < 3:
            errors.append(f"{label} is too short (minimum 3 characters).")
        elif len(value) > 2000:
            errors.append(f"{label} is too long (maximum 2000 characters).")

    # Budget: try to detect a number
    budget_str = inputs.get("budget", "")
    if budget_str and not re.search(r"\d", budget_str):
        errors.append("Budget should include a numeric value (e.g., ₹5 lakhs, $10,000).")

    return len(errors) == 0, errors


# ────────────────────────────────────────────────────────────────────────────
# Text & Formatting Utilities
# ────────────────────────────────────────────────────────────────────────────
def sanitise_filename(name: str, max_length: int = 50) -> str:
    """
    Convert a string to a safe filename (alphanumeric + hyphens).

    Example: "My Startup: Idea!" → "My-Startup-Idea"
    """
    # Normalise unicode
    name = unicodedata.normalize("NFKD", name)
    name = name.encode("ascii", "ignore").decode("ascii")
    # Replace spaces and special chars
    name = re.sub(r"[^\w\s-]", "", name)
    name = re.sub(r"[\s_]+", "-", name.strip())
    return name[:max_length]


def truncate_text(text: str, max_chars: int = 500, suffix: str = "…") -> str:
    """Truncate text to max_chars and append suffix if truncated."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rsplit(" ", 1)[0] + suffix


def word_count(text: str) -> int:
    """Return the word count of a text string."""
    return len(text.split())


def format_elapsed(seconds: float) -> str:
    """Format seconds as a human-readable duration string."""
    if seconds < 60:
        return f"{seconds:.1f}s"
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes}m {secs}s"


# ────────────────────────────────────────────────────────────────────────────
# File Utilities
# ────────────────────────────────────────────────────────────────────────────
def ensure_dir(path: str) -> Path:
    """Create directory (and parents) if it doesn't exist. Return Path object."""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def generate_report_filename(startup_idea: str, ext: str = "pdf") -> str:
    """
    Generate a timestamped report filename.

    Example: "VenturePilot_AI-Grocery-App_2024-01-15_14-30.pdf"
    """
    safe_name = sanitise_filename(startup_idea, max_length=30)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    return f"VenturePilot_AI-{safe_name}_{timestamp}.{ext}"


def list_uploaded_pdfs(upload_dir: str) -> List[str]:
    """Return list of PDF filenames in the upload directory."""
    p = Path(upload_dir)
    if not p.exists():
        return []
    return sorted([f.name for f in p.glob("*.pdf")])


def save_uploaded_file(file_bytes: bytes, filename: str, upload_dir: str) -> str:
    """
    Save uploaded file bytes to disk.

    Returns the full path to the saved file.
    """
    ensure_dir(upload_dir)
    safe_name = sanitise_filename(Path(filename).stem) + ".pdf"
    dest = Path(upload_dir) / safe_name
    dest.write_bytes(file_bytes)
    return str(dest)


# ────────────────────────────────────────────────────────────────────────────
# Blueprint Utilities
# ────────────────────────────────────────────────────────────────────────────
def blueprint_word_count(sections: Dict[str, str]) -> Dict[str, int]:
    """Return word counts for each section of a blueprint."""
    return {name: word_count(text) for name, text in sections.items()}


def estimate_read_time(sections: Dict[str, str], wpm: int = 200) -> str:
    """Estimate total reading time for the entire blueprint."""
    total_words = sum(word_count(t) for t in sections.values())
    minutes = max(1, round(total_words / wpm))
    return f"~{minutes} min read ({total_words:,} words)"


# ────────────────────────────────────────────────────────────────────────────
# Startup Score Computation
# ────────────────────────────────────────────────────────────────────────────
def compute_startup_scores(sections: Dict[str, str], inputs: Dict[str, str]) -> Dict[str, int]:
    """
    Compute heuristic startup scores based on the generated blueprint content.

    The scores are derived from keyword density, section richness, and input signals.
    All scores are integers in the range [0, 100].

    Keys returned
    ─────────────
    innovation, market, scalability, revenue, investment, risk, overall
    """
    full_text = " ".join(sections.values()).lower()
    wc_total  = word_count(full_text) or 1  # avoid /0

    # ── Helper: keyword density score (0–100) ───────────────────────────────
    def _kw_score(keywords: List[str], max_score: int = 100, cap: int = 20) -> int:
        hits = sum(full_text.count(kw) for kw in keywords)
        return min(max_score, round((hits / cap) * max_score))

    # ── Innovation ────────────────────────────────────────────────────────────
    innovation = _kw_score(
        ["unique", "innovative", "patent", "novel", "first", "ai", "machine learning",
         "proprietary", "disruption", "breakthrough", "cutting-edge", "differentiat"],
        cap=18,
    )
    # Boost for AI/tech industry
    if any(t in inputs.get("industry", "").lower() for t in ["ai", "tech", "saas", "fintech"]):
        innovation = min(100, innovation + 10)

    # ── Market Potential ──────────────────────────────────────────────────────
    market = _kw_score(
        ["tam", "sam", "som", "billion", "million", "market size", "growing",
         "demand", "opportunity", "addressable", "cagr", "trend"],
        cap=15,
    )

    # ── Scalability ───────────────────────────────────────────────────────────
    scalability = _kw_score(
        ["scale", "scalable", "saas", "platform", "api", "cloud", "automat",
         "network effect", "viral", "international", "global", "expansion"],
        cap=14,
    )

    # ── Revenue Model ─────────────────────────────────────────────────────────
    revenue = _kw_score(
        ["revenue", "subscription", "monetiz", "pricing", "unit economics",
         "arpu", "ltv", "cac", "margin", "profit", "stream", "freemium"],
        cap=14,
    )

    # ── Investment Readiness ──────────────────────────────────────────────────
    investment = _kw_score(
        ["investor", "funding", "seed", "series", "pitch", "valuation",
         "traction", "metrics", "milestone", "dpiit", "startup india", "angel"],
        cap=14,
    )

    # ── Risk Level (inverse – fewer risk keywords = lower risk = higher score) ──
    risk_hits = sum(
        full_text.count(kw)
        for kw in ["risk", "challenge", "barrier", "threat", "competition",
                   "regulatory", "uncertain", "failure", "debt", "loss"]
    )
    # Invert: many risk mentions → lower risk score
    risk_raw   = min(100, round((risk_hits / 25) * 100))
    risk_score = max(0, 100 - risk_raw)   # higher score = lower risk

    # ── Section richness bonus ────────────────────────────────────────────────
    section_count  = len([v for v in sections.values() if len(v) > 100])
    richness_bonus = min(10, section_count)   # up to +10 for full coverage

    # ── Overall (weighted average) ────────────────────────────────────────────
    raw_overall = (
        innovation  * 0.20 +
        market      * 0.20 +
        scalability * 0.15 +
        revenue     * 0.15 +
        investment  * 0.15 +
        risk_score  * 0.15
    )
    overall = min(100, round(raw_overall + richness_bonus))

    # Ensure all scores are in valid range
    def _clamp(v: int) -> int:
        return max(10, min(100, v))

    return {
        "innovation":  _clamp(innovation),
        "market":      _clamp(market),
        "scalability": _clamp(scalability),
        "revenue":     _clamp(revenue),
        "investment":  _clamp(investment),
        "risk":        _clamp(risk_score),
        "overall":     _clamp(overall),
    }
