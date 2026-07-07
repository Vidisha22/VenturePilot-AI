"""
app.py
───────
VenturePilot AI – Startup Blueprint Generator
Main Streamlit application.

Run with:
    streamlit run app.py
"""

from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import Dict, Optional

import streamlit as st
from dotenv import load_dotenv

# ── Load .env before anything else ──────────────────────────────────────────
load_dotenv(override=False)

# ── Internal imports ─────────────────────────────────────────────────────────
from config.settings import (
    APP_TITLE,
    UPLOAD_DIR,
    REPORT_OUTPUT_DIR,
    GRANITE_MODEL_ID,
    WATSONX_URL,
    validate_credentials,
)
from utils.helpers import (
    setup_logging,
    validate_startup_inputs,
    save_uploaded_file,
    list_uploaded_pdfs,
    estimate_read_time,
    format_elapsed,
    blueprint_word_count,
    compute_startup_scores,
)

# ── Logging ──────────────────────────────────────────────────────────────────
setup_logging("INFO")
logger = logging.getLogger(__name__)

# ── App version ──────────────────────────────────────────────────────────────
APP_VERSION = "2.0.0"

# ────────────────────────────────────────────────────────────────────────────
# Page Config  (MUST be first Streamlit call)
# ────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="VenturePilot AI – Startup Blueprint Generator",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": "https://github.com/ibm/venturepilot-ai",
        "Report a bug": None,
        "About": "VenturePilot AI – Startup Blueprint Generator powered by IBM Granite on watsonx.ai",
    },
)

# ────────────────────────────────────────────────────────────────────────────
# Global CSS
# ────────────────────────────────────────────────────────────────────────────
def _inject_css() -> None:
    st.markdown(
        """
        <style>
        /* ── Font ── */
        html, body, [class*="css"] {
            font-family: -apple-system, "Segoe UI", system-ui, sans-serif;
        }

        /* ── Sidebar background & non-input text ── */
        section[data-testid="stSidebar"] {
            background: linear-gradient(170deg, #0b1528 0%, #0f2a50 60%, #1a1040 100%);
            border-right: 1px solid rgba(255,255,255,0.06);
        }
        /* Light text for labels, captions, markdown — but NOT input elements */
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] .stMarkdown,
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] span,
        section[data-testid="stSidebar"] small,
        section[data-testid="stSidebar"] div[data-testid="stCaptionContainer"],
        section[data-testid="stSidebar"] .stExpander summary,
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3,
        section[data-testid="stSidebar"] h4 {
            color: #e2e8f0 !important;
        }
        /* Sidebar inputs: semi-transparent dark background, light typed text */
        section[data-testid="stSidebar"] .stTextInput input,
        section[data-testid="stSidebar"] .stTextArea textarea,
        section[data-testid="stSidebar"] .stSelectbox > div > div {
            background: rgba(255,255,255,0.07) !important;
            border: 1px solid rgba(255,255,255,0.18) !important;
            color: #f1f5f9 !important;
            border-radius: 8px !important;
        }
        section[data-testid="stSidebar"] .stTextInput input::placeholder,
        section[data-testid="stSidebar"] .stTextArea textarea::placeholder {
            color: rgba(148,163,184,0.7) !important;
            opacity: 1 !important;
        }
        section[data-testid="stSidebar"] .stTextInput input:focus,
        section[data-testid="stSidebar"] .stTextArea textarea:focus {
            border-color: rgba(100,160,255,0.5) !important;
            box-shadow: 0 0 0 2px rgba(100,160,255,0.1) !important;
        }
        section[data-testid="stSidebar"] hr {
            border-color: rgba(255,255,255,0.1) !important;
        }

        /* ── ALL inputs: dark typed text, white background ── */
        /* Target every input/textarea globally — broadest possible selectors   */
        /* so nothing inside Streamlit's nested div wrappers escapes this rule.  */
        input, textarea {
            color: #111827 !important;
            background-color: #ffffff !important;
            -webkit-text-fill-color: #111827 !important;
        }
        input::placeholder, textarea::placeholder {
            color: #9ca3af !important;
            -webkit-text-fill-color: #9ca3af !important;
            opacity: 1 !important;
        }
        /* BaseWeb / Streamlit internal input wrappers */
        [data-baseweb="input"] input,
        [data-baseweb="textarea"] textarea,
        [data-baseweb="base-input"] input,
        [data-baseweb="base-input"] textarea {
            color: #111827 !important;
            background-color: #ffffff !important;
            -webkit-text-fill-color: #111827 !important;
        }
        [data-baseweb="input"] input::placeholder,
        [data-baseweb="textarea"] textarea::placeholder,
        [data-baseweb="base-input"] input::placeholder,
        [data-baseweb="base-input"] textarea::placeholder {
            color: #9ca3af !important;
            -webkit-text-fill-color: #9ca3af !important;
            opacity: 1 !important;
        }
        /* BaseWeb input container background */
        [data-baseweb="input"],
        [data-baseweb="base-input"],
        [data-baseweb="textarea"] {
            background-color: #ffffff !important;
        }
        /* Focus ring */
        input:focus, textarea:focus {
            outline: none !important;
            border-color: #1B4FD8 !important;
            box-shadow: 0 0 0 2px rgba(27,79,216,0.12) !important;
        }
        /* Selectbox trigger text */
        [data-baseweb="select"] [data-testid="stSelectbox"],
        [data-baseweb="select"] div[role="combobox"],
        [data-baseweb="select"] div[role="button"],
        [data-baseweb="select"] input {
            color: #111827 !important;
            -webkit-text-fill-color: #111827 !important;
            background-color: #ffffff !important;
        }
        /* Dropdown option list */
        [data-baseweb="popover"] li,
        [data-baseweb="menu"] li {
            color: #111827 !important;
            background: #ffffff !important;
        }
        [data-baseweb="popover"] li:hover,
        [data-baseweb="menu"] li:hover {
            background: #eff6ff !important;
        }
        /* Re-apply sidebar input overrides AFTER the global rule so dark      */
        /* sidebar inputs keep their light text (#f1f5f9 on dark background)   */
        section[data-testid="stSidebar"] input,
        section[data-testid="stSidebar"] textarea {
            color: #f1f5f9 !important;
            background-color: rgba(255,255,255,0.07) !important;
            -webkit-text-fill-color: #f1f5f9 !important;
        }
        section[data-testid="stSidebar"] input::placeholder,
        section[data-testid="stSidebar"] textarea::placeholder {
            color: rgba(148,163,184,0.75) !important;
            -webkit-text-fill-color: rgba(148,163,184,0.75) !important;
            opacity: 1 !important;
        }
        section[data-testid="stSidebar"] [data-baseweb="input"],
        section[data-testid="stSidebar"] [data-baseweb="base-input"],
        section[data-testid="stSidebar"] [data-baseweb="textarea"] {
            background-color: rgba(255,255,255,0.07) !important;
        }

        /* ── Main background ── */
        .main .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
            max-width: 1100px;
        }

        /* ── Hero banner ── */
        .hero-banner {
            background: linear-gradient(135deg, #1a3fc4 0%, #2d1fa8 50%, #5b21b6 100%);
            border-radius: 18px;
            padding: 2.8rem 2.5rem;
            color: white;
            margin-bottom: 1.8rem;
            position: relative;
            overflow: hidden;
        }
        .hero-banner::before {
            content: '';
            position: absolute;
            top: -30px; right: -30px;
            width: 200px; height: 200px;
            background: rgba(255,255,255,0.04);
            border-radius: 50%;
        }
        .hero-banner::after {
            content: '';
            position: absolute;
            bottom: -50px; left: 30%;
            width: 300px; height: 300px;
            background: rgba(255,255,255,0.03);
            border-radius: 50%;
        }
        .hero-banner h1 {
            font-size: 2.5rem;
            font-weight: 800;
            margin: 0 0 0.5rem;
            letter-spacing: -0.5px;
        }
        .hero-banner p {
            font-size: 1.05rem;
            opacity: 0.85;
            margin: 0.3rem 0 0;
            font-weight: 400;
        }
        .hero-tagline {
            display: inline-block;
            background: rgba(255,255,255,0.12);
            border: 1px solid rgba(255,255,255,0.2);
            border-radius: 20px;
            padding: 0.3rem 1rem;
            font-size: 0.8rem;
            font-weight: 500;
            margin-bottom: 0.8rem;
            letter-spacing: 0.5px;
        }

        /* ── Feature cards ── */
        .feature-card {
            background: #ffffff;
            border: 1px solid #e5e7eb;
            border-radius: 14px;
            padding: 1.4rem 1.3rem;
            margin-bottom: 0.8rem;
            transition: border-color 0.2s, box-shadow 0.2s;
            height: 100%;
        }
        .feature-card:hover {
            border-color: #93c5fd;
            box-shadow: 0 4px 16px rgba(27,79,216,0.08);
        }
        .feature-card .card-icon {
            font-size: 1.8rem;
            margin-bottom: 0.6rem;
            display: block;
        }
        .feature-card h4 {
            font-size: 0.97rem;
            font-weight: 700;
            color: #1f2328;
            margin: 0 0 0.4rem;
        }
        .feature-card p {
            color: #57606a;
            font-size: 0.84rem;
            line-height: 1.5;
            margin: 0;
        }

        /* ── Section cards ── */
        .section-card {
            background: white;
            border: 1px solid #e5e7eb;
            border-radius: 12px;
            padding: 1.4rem;
            margin-bottom: 0.8rem;
        }
        .section-card h3 {
            font-size: 1.05rem;
            font-weight: 700;
            color: #1B4FD8;
            margin: 0 0 0.6rem;
            padding-bottom: 0.5rem;
            border-bottom: 2px solid #e0e7ff;
        }

        /* ── Agent progress pills ── */
        .agent-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 0.5rem;
            margin: 0.8rem 0;
        }
        .agent-pill {
            display: flex;
            align-items: center;
            gap: 0.4rem;
            padding: 0.5rem 0.75rem;
            border-radius: 10px;
            font-size: 0.78rem;
            font-weight: 500;
            border: 1px solid transparent;
        }
        .pill-pending  { background:#f8fafc; color:#64748b; border-color:#e2e8f0; }
        .pill-running  { background:#eff6ff; color:#1d4ed8; border-color:#bfdbfe; }
        .pill-done     { background:#f0fdf4; color:#166534; border-color:#bbf7d0; }
        .pill-error    { background:#fef2f2; color:#991b1b; border-color:#fecaca; }

        /* ── Stats row ── */
        .stat-box {
            background: white;
            border: 1px solid #e5e7eb;
            border-radius: 12px;
            padding: 1.2rem 1rem;
            text-align: center;
        }
        .stat-box .stat-value {
            font-size: 1.75rem;
            font-weight: 800;
            color: #1B4FD8;
            letter-spacing: -0.5px;
        }
        .stat-box .stat-label {
            font-size: 0.76rem;
            color: #57606a;
            margin-top: 0.2rem;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.4px;
        }

        /* ── Score dashboard ── */
        .score-card {
            background: white;
            border: 1px solid #e5e7eb;
            border-radius: 12px;
            padding: 1rem 1.2rem;
            margin-bottom: 0.5rem;
        }
        .score-card .score-label {
            font-size: 0.82rem;
            font-weight: 600;
            color: #374151;
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.4rem;
        }
        .score-badge {
            background: #eff6ff;
            color: #1d4ed8;
            padding: 0.1rem 0.5rem;
            border-radius: 10px;
            font-size: 0.75rem;
            font-weight: 700;
        }
        .score-badge.high  { background:#f0fdf4; color:#166534; }
        .score-badge.med   { background:#fffbeb; color:#92400e; }
        .score-badge.low   { background:#fef2f2; color:#991b1b; }

        /* ── Overall score circle ── */
        .overall-score {
            background: linear-gradient(135deg, #1B4FD8, #5b21b6);
            border-radius: 16px;
            padding: 1.5rem;
            text-align: center;
            color: white;
        }
        .overall-score .big-number {
            font-size: 3rem;
            font-weight: 900;
            line-height: 1;
        }
        .overall-score .big-label {
            font-size: 0.8rem;
            opacity: 0.8;
            margin-top: 0.3rem;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        /* ── Buttons ── */
        .stButton > button {
            border-radius: 8px !important;
            font-weight: 600 !important;
            transition: all 0.15s ease !important;
        }
        div[data-testid="stButton"] > button[kind="primary"] {
            background: linear-gradient(135deg, #1B4FD8, #5b21b6) !important;
            border: none !important;
            color: white !important;
            box-shadow: 0 2px 8px rgba(27,79,216,0.3) !important;
        }

        /* ── Tabs ── */
        .stTabs [data-baseweb="tab"] {
            font-weight: 500;
            font-size: 0.85rem;
            padding: 0.6rem 1rem;
        }
        .stTabs [aria-selected="true"] {
            color: #1B4FD8 !important;
            border-bottom-color: #1B4FD8 !important;
            font-weight: 700 !important;
        }

        /* ── Blueprint content ── */
        .blueprint-content {
            background: #fafbfc;
            border-left: 3px solid #1B4FD8;
            padding: 1.4rem 1.6rem;
            border-radius: 0 10px 10px 0;
            font-size: 0.91rem;
            line-height: 1.75;
            color: #1f2328;
        }

        /* ── Credential warning ── */
        .cred-warning {
            background: #fffbeb;
            border: 1px solid #f59e0b;
            border-left: 4px solid #f59e0b;
            border-radius: 10px;
            padding: 1rem 1.3rem;
            color: #78350f;
        }

        /* ── Info chips ── */
        .info-chip {
            display: inline-flex;
            align-items: center;
            gap: 0.3rem;
            background: #f0f4ff;
            border: 1px solid #c7d7fd;
            border-radius: 8px;
            padding: 0.25rem 0.7rem;
            font-size: 0.77rem;
            color: #3730a3;
            font-weight: 500;
            margin: 0.15rem;
        }

        /* ── Sidebar info blocks ── */
        .sidebar-info-block {
            background: rgba(255,255,255,0.06);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 10px;
            padding: 0.8rem 1rem;
            margin-bottom: 0.6rem;
        }
        .sidebar-info-block .sib-title {
            font-size: 0.7rem;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            color: #94a3b8;
            margin-bottom: 0.4rem;
            font-weight: 600;
        }
        .sidebar-info-block .sib-value {
            font-size: 0.82rem;
            color: #e2e8f0;
            font-weight: 500;
        }

        /* ── Success banner ── */
        .success-banner {
            background: linear-gradient(135deg, #065f46, #047857);
            border-radius: 12px;
            padding: 1rem 1.5rem;
            color: white;
            margin: 1rem 0;
            display: flex;
            align-items: center;
            gap: 0.8rem;
        }
        .success-banner .sb-icon { font-size: 1.6rem; }
        .success-banner .sb-text { font-size: 0.95rem; font-weight: 600; }
        .success-banner .sb-sub  { font-size: 0.8rem; opacity: 0.85; margin-top: 0.1rem; }

        /* ── Footer ── */
        .app-footer {
            text-align: center;
            color: #94a3b8;
            font-size: 0.76rem;
            margin-top: 3rem;
            padding-top: 1.2rem;
            border-top: 1px solid #e5e7eb;
        }

        /* ── RAG status badge ── */
        .rag-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.3rem;
            padding: 0.2rem 0.6rem;
            border-radius: 6px;
            font-size: 0.72rem;
            font-weight: 600;
        }
        .rag-active   { background: #f0fdf4; color: #166534; border: 1px solid #bbf7d0; }
        .rag-inactive { background: #f8fafc; color: #64748b; border: 1px solid #e2e8f0; }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ────────────────────────────────────────────────────────────────────────────
# Section metadata
# ────────────────────────────────────────────────────────────────────────────
SECTION_ICONS = {
    "Business Summary & BMC":         "💡",
    "Market Analysis":                 "📊",
    "Competitor Analysis & SWOT":      "⚔️",
    "Revenue Model & Growth Roadmap":  "💰",
    "Funding & Legal Advisory":        "🏦",
    "Marketing Strategy":              "📣",
    "Investor Pitch":                  "🎯",
}

SECTION_DESCRIPTIONS = {
    "Business Summary & BMC":         "Executive summary, Business Model Canvas (9 blocks), UVP & feasibility assessment",
    "Market Analysis":                 "TAM/SAM/SOM sizing, market trends, customer personas & geographic opportunity",
    "Competitor Analysis & SWOT":      "Competitive landscape, SWOT matrix, positioning & differentiation strategy",
    "Revenue Model & Growth Roadmap":  "Revenue streams, unit economics, 3-year financial projections & growth phases",
    "Funding & Legal Advisory":        "Startup India/MSME schemes, DPIIT, MUDRA loans, legal structure & compliance",
    "Marketing Strategy":              "GTM plan, digital channels, content strategy & 90-day launch playbook",
    "Investor Pitch":                  "12-slide pitch deck narrative, elevator pitch & investor Q&A preparation",
}


# ────────────────────────────────────────────────────────────────────────────
# Session-state helpers
# ────────────────────────────────────────────────────────────────────────────
def _init_session() -> None:
    defaults = {
        "blueprint":               None,
        "generation_in_progress":  False,
        "pdf_path":                None,
        "agent_statuses":          {},
        "rag_ingested_files":      [],
        "startup_scores":          None,
        # Total tokens consumed across all agent calls in the last run.
        # Set from blueprint.total_tokens after generation completes.
        "total_tokens":            0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


# ────────────────────────────────────────────────────────────────────────────
# Sidebar
# ────────────────────────────────────────────────────────────────────────────
def _render_sidebar() -> Optional[Dict[str, str]]:
    """Render the sidebar and return startup inputs on form submit."""
    with st.sidebar:
        # ── Brand header ──────────────────────────────────────────────────
        st.markdown(
            """
            <div style="text-align:center; padding: 1.2rem 0 0.8rem;">
                <div style="font-size:2.8rem; margin-bottom:0.3rem;">🚀</div>
                <div style="font-size:1.25rem; font-weight:800; color:#f1f5f9;
                            letter-spacing:-0.3px;">VenturePilot AI</div>
                <div style="font-size:0.72rem; color:#64748b; margin-top:0.2rem;
                            letter-spacing:0.5px; text-transform:uppercase;">
                    Startup Blueprint Generator
                </div>
            </div>
            <hr/>
            """,
            unsafe_allow_html=True,
        )

        # ── Credentials status ─────────────────────────────────────────────
        creds_ok, _creds_msg = validate_credentials()
        if creds_ok:
            st.markdown(
                '<div class="sidebar-info-block">'
                '<div class="sib-title">🔗 IBM watsonx.ai Status</div>'
                '<div class="sib-value">✅ Connected &amp; Ready</div>'
                '</div>',
                unsafe_allow_html=True,
            )
        else:
            st.error("⚠️ IBM Credentials Missing")
            with st.expander("How to fix"):
                st.markdown(
                    """
                    1. Copy `.env.example` → `.env`
                    2. Fill in `IBM_API_KEY`, `WATSONX_PROJECT_ID`, `WATSONX_URL`
                    3. Restart the app
                    """
                )

        # ── Startup Input Form ────────────────────────────────────────────
        st.markdown("### 💡 Your Startup Details")

        with st.form("startup_form", clear_on_submit=False):
            idea = st.text_area(
                "Startup Idea *",
                placeholder="e.g. An AI-powered platform that helps small farmers get real-time crop disease diagnosis via smartphone photos",
                height=115,
                help="Describe your startup idea in 2–5 sentences.",
            )
            industry = st.selectbox(
                "Industry *",
                options=[
                    "AgriTech", "EdTech", "FinTech", "HealthTech",
                    "E-Commerce", "SaaS / B2B Software", "Clean Energy / GreenTech",
                    "Logistics & Supply Chain", "Food & Beverage", "Real Estate / PropTech",
                    "Travel & Hospitality", "Media & Entertainment", "HR Tech",
                    "Cybersecurity", "AI / Machine Learning", "IoT / Hardware",
                    "Fashion & Lifestyle", "LegalTech", "Other",
                ],
                help="Select the primary industry your startup operates in.",
            )
            target_audience = st.text_input(
                "Target Audience *",
                placeholder="e.g. Small & marginal farmers aged 25–55 in rural India",
                help="Who are your primary customers?",
            )
            budget = st.text_input(
                "Available Budget *",
                placeholder="e.g. ₹10 Lakhs, $20,000, Bootstrapped",
                help="Your initial capital or funding runway.",
            )
            location = st.text_input(
                "Location / Market *",
                placeholder="e.g. Maharashtra, India / Pan-India / South-East Asia",
                help="Primary geography for launch.",
            )

            submitted = st.form_submit_button(
                "🚀 Generate Startup Blueprint",
                use_container_width=True,
                type="primary",
            )

        if submitted:
            return {
                "idea":            idea.strip(),
                "industry":        industry,
                "target_audience": target_audience.strip(),
                "budget":          budget.strip(),
                "location":        location.strip(),
            }

        st.markdown("---")

        # ── RAG Document Upload ───────────────────────────────────────────
        _render_rag_uploader()

        st.markdown("---")

        # ── Project Information ───────────────────────────────────────────
        st.markdown("### ℹ️ Project Info")

        # Model info
        short_model = GRANITE_MODEL_ID.split("/")[-1] if "/" in GRANITE_MODEL_ID else GRANITE_MODEL_ID
        region = WATSONX_URL.replace("https://", "").replace(".ml.cloud.ibm.com", "")

        st.markdown(
            f"""
            <div class="sidebar-info-block">
                <div class="sib-title">🤖 AI Model</div>
                <div class="sib-value">{short_model}</div>
            </div>
            <div class="sidebar-info-block">
                <div class="sib-title">🌐 Region</div>
                <div class="sib-value">{region}</div>
            </div>
            <div class="sidebar-info-block">
                <div class="sib-title">🛠️ Version</div>
                <div class="sib-value">v{APP_VERSION}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Tech stack chips
        st.markdown("**Tech Stack**")
        st.markdown(
            """
            <div>
                <span class="info-chip">🤖 IBM Granite</span>
                <span class="info-chip">☁️ watsonx.ai</span>
                <span class="info-chip">🗄️ ChromaDB</span>
                <span class="info-chip">🔍 RAG</span>
                <span class="info-chip">🎨 Streamlit</span>
                <span class="info-chip">📄 ReportLab</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("---")

        # ── Quick guide ────────────────────────────────────────────────────
        with st.expander("📖 How it works"):
            st.markdown(
                """
                1. **Fill** in your startup details above
                2. *(Optional)* Upload PDFs to enable RAG-enhanced responses
                3. **Click** "Generate Startup Blueprint"
                4. Watch **7 AI agents** analyse your idea in real-time
                5. Explore the results in the **Score Dashboard** and **Sections**
                6. **Download** the professionally formatted PDF report
                """
            )

        st.markdown(
            "<div style='color:#475569;font-size:0.71rem;text-align:center;margin-top:0.8rem;'>"
            "Powered by IBM Granite &amp; watsonx.ai<br/>"
            "Built with ❤️ using Python &amp; Streamlit"
            "</div>",
            unsafe_allow_html=True,
        )

    return None


def _render_rag_uploader() -> None:
    """Render the RAG PDF upload widget in the sidebar."""
    st.markdown("### 📚 Knowledge Base (RAG)")

    # RAG status badge
    existing = list_uploaded_pdfs(UPLOAD_DIR)
    rag_count = len(existing)
    if rag_count > 0:
        st.markdown(
            f'<span class="rag-badge rag-active">✅ {rag_count} PDF(s) indexed</span>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<span class="rag-badge rag-inactive">○ No documents loaded</span>',
            unsafe_allow_html=True,
        )

    st.caption("Upload startup-related PDFs to enhance AI responses")

    uploaded_files = st.file_uploader(
        "Upload PDFs",
        type=["pdf"],
        accept_multiple_files=True,
        label_visibility="collapsed",
        key="pdf_uploader",
    )

    if uploaded_files:
        from core.rag_engine import get_rag_engine
        rag = get_rag_engine()

        for uf in uploaded_files:
            if uf.name not in st.session_state["rag_ingested_files"]:
                with st.spinner(f"Indexing {uf.name}…"):
                    try:
                        saved_path = save_uploaded_file(uf.read(), uf.name, UPLOAD_DIR)
                        result = rag.ingest_pdf(saved_path)
                        st.success(f"✅ {uf.name}: {result['chunks_added']} chunks")
                        st.session_state["rag_ingested_files"].append(uf.name)
                    except Exception as e:
                        st.error(f"❌ Failed: {e}")

    # RAG stats
    if existing:
        try:
            from core.rag_engine import get_rag_engine
            stats = get_rag_engine().get_stats()
            st.caption(f"📊 {stats['total_chunks']} total chunks from {len(existing)} file(s)")
        except Exception:
            pass

        with st.expander(f"Indexed files ({len(existing)})"):
            for f in existing:
                st.caption(f"• {f}")

        if st.button("🗑️ Clear Knowledge Base", key="clear_rag"):
            try:
                from core.rag_engine import get_rag_engine
                get_rag_engine().clear_collection()
                st.session_state["rag_ingested_files"] = []
                st.success("Knowledge base cleared.")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")


# ────────────────────────────────────────────────────────────────────────────
# Agent Progress Display
# ────────────────────────────────────────────────────────────────────────────
def _render_agent_progress(statuses: Dict[str, str]) -> None:
    """Render a responsive agent status grid."""
    status_icons = {
        "pending": "⏳", "running": "⚡", "done": "✅", "error": "❌"
    }
    pill_classes = {
        "pending": "pill-pending", "running": "pill-running",
        "done": "pill-done", "error": "pill-error",
    }
    pills_html = ""
    for section, status in statuses.items():
        icon  = SECTION_ICONS.get(section, "🔹")
        sname = section.split("&")[0].strip()
        sicon = status_icons.get(status, "⏳")
        cls   = pill_classes.get(status, "pill-pending")
        pills_html += (
            f'<div class="agent-pill {cls}">'
            f'{icon} {sicon} {sname}</div>'
        )

    st.markdown(
        f'<div class="agent-grid">{pills_html}</div>',
        unsafe_allow_html=True,
    )


# ────────────────────────────────────────────────────────────────────────────
# Blueprint Generation
# ────────────────────────────────────────────────────────────────────────────
def _run_blueprint_generation(
    inputs: Dict[str, str],
    notify_placeholder: "st.delta_generator.DeltaGenerator | None" = None,
) -> None:
    """
    Orchestrate all agents with live progress, then compute scores and PDF.

    Parameters
    ──────────
    inputs              : Startup context dict from the sidebar form.
    notify_placeholder  : A pre-created st.empty() that lives at the top of
                          the main area (below the hero banner).  The "running"
                          banner is written into it immediately so the user sees
                          it at the top of the page rather than at the bottom.
    """
    from agents.orchestrator import BlueprintOrchestrator, AGENT_REGISTRY

    # Reset state
    section_names = [s for s, _ in AGENT_REGISTRY]
    st.session_state["agent_statuses"]         = {s: "pending" for s in section_names}
    st.session_state["blueprint"]              = None
    st.session_state["pdf_path"]               = None
    st.session_state["startup_scores"]         = None
    st.session_state["generation_in_progress"] = True

    orchestrator = BlueprintOrchestrator()

    # ── "Running" banner — written into the top-of-page placeholder ──────
    _BANNER_HTML = (
        '<div class="success-banner" style="background:linear-gradient(135deg,#1e3a8a,#1d4ed8);">'
        '<span class="sb-icon">⚡</span>'
        '<div><div class="sb-text">Generating your Startup Blueprint…</div>'
        '<div class="sb-sub">7 AI agents are now analysing your idea. This takes 2–5 minutes.</div>'
        '</div></div>'
    )
    if notify_placeholder is not None:
        notify_placeholder.markdown(_BANNER_HTML, unsafe_allow_html=True)
    else:
        st.markdown(_BANNER_HTML, unsafe_allow_html=True)

    progress_bar      = st.progress(0, text="Initialising agents…")
    status_placeholder = st.empty()

    def on_progress(section_name: str, current: int, total: int) -> None:
        for s in section_names[:current - 1]:
            st.session_state["agent_statuses"][s] = "done"
        st.session_state["agent_statuses"][section_name] = "running"

        pct = int((current - 1) / total * 100)
        icon = SECTION_ICONS.get(section_name, "🔹")
        progress_bar.progress(
            pct,
            text=f"{icon} Running {section_name} ({current}/{total})…",
        )
        with status_placeholder.container():
            _render_agent_progress(st.session_state["agent_statuses"])

    # ── Run orchestrator ──────────────────────────────────────────────────
    try:
        blueprint = orchestrator.run(inputs, on_progress=on_progress)
    except Exception as exc:
        logger.error("Orchestrator failed: %s", exc)
        if notify_placeholder is not None:
            notify_placeholder.empty()          # remove the "running" banner
        st.error(
            f"⚠️ Blueprint generation encountered a critical error: {exc}\n\n"
            "Please check your IBM watsonx.ai credentials and network connectivity, then retry."
        )
        st.session_state["generation_in_progress"] = False
        return

    # Mark final statuses
    for sname in section_names:
        if sname in blueprint.errors:
            st.session_state["agent_statuses"][sname] = "error"
        else:
            st.session_state["agent_statuses"][sname] = "done"

    with status_placeholder.container():
        _render_agent_progress(st.session_state["agent_statuses"])

    progress_bar.progress(100, text="✅ Blueprint Generated!")

    # Clear the "running" banner now that generation is complete
    if notify_placeholder is not None:
        notify_placeholder.empty()

    # ── Compute startup scores ─────────────────────────────────────────────
    try:
        scores = compute_startup_scores(blueprint.sections, inputs)
        st.session_state["startup_scores"] = scores
    except Exception as e:
        logger.warning("Score computation failed: %s", e)

    st.session_state["blueprint"]              = blueprint
    st.session_state["generation_in_progress"] = False

    # ── Auto-generate PDF ──────────────────────────────────────────────────
    if blueprint.sections:
        with st.spinner("📄 Generating professional PDF report…"):
            try:
                from utils.pdf_generator import generate_blueprint_pdf
                pdf_path = generate_blueprint_pdf(
                    blueprint, REPORT_OUTPUT_DIR,
                    scores=st.session_state.get("startup_scores"),
                )
                st.session_state["pdf_path"] = pdf_path
                st.success(f"✅ PDF report ready — {Path(pdf_path).name}")
            except Exception as e:
                logger.error("PDF generation failed: %s", e)
                st.warning(
                    f"⚠️ PDF generation failed: {e}\n\n"
                    "Blueprint is still available to view on screen."
                )


# ────────────────────────────────────────────────────────────────────────────
# Score Dashboard
# ────────────────────────────────────────────────────────────────────────────
def _render_score_dashboard(scores: dict) -> None:
    """Render the Startup Score Dashboard with metrics and progress bars."""
    st.markdown("## 📈 Startup Score Dashboard")

    score_metrics = [
        ("Innovation Score",    "innovation",    "💡"),
        ("Market Potential",    "market",        "📊"),
        ("Scalability",         "scalability",   "📈"),
        ("Revenue Model",       "revenue",       "💰"),
        ("Investment Readiness","investment",    "🏦"),
        ("Risk Level",          "risk",          "⚠️"),
    ]

    overall = scores.get("overall", 72)

    # Layout: 2 cols – left has metrics, right has overall score
    left, right = st.columns([3, 1])

    with right:
        # Determine grade
        grade = "A" if overall >= 80 else "B" if overall >= 65 else "C" if overall >= 50 else "D"
        grade_color = (
            "#166534" if overall >= 80 else
            "#1d4ed8" if overall >= 65 else
            "#92400e" if overall >= 50 else
            "#991b1b"
        )
        st.markdown(
            f"""
            <div class="overall-score">
                <div style="font-size:0.75rem; opacity:0.75; text-transform:uppercase;
                            letter-spacing:1px; margin-bottom:0.3rem;">Overall Score</div>
                <div class="big-number">{overall}</div>
                <div style="font-size:0.7rem; opacity:0.7; margin-top:0.2rem;">/100</div>
                <div style="font-size:1.8rem; margin-top:0.5rem; font-weight:900;">{grade}</div>
                <div class="big-label">Grade</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("<br/>", unsafe_allow_html=True)
        # Interpretation
        if overall >= 80:
            st.success("🌟 Excellent startup potential!")
        elif overall >= 65:
            st.info("👍 Strong startup with refinement opportunities")
        elif overall >= 50:
            st.warning("⚡ Moderate potential — address key gaps")
        else:
            st.error("🔧 Needs significant work before launch")

    with left:
        cols = st.columns(2)
        for idx, (label, key, icon) in enumerate(score_metrics):
            val = scores.get(key, 50)
            badge_cls = "high" if val >= 70 else "med" if val >= 45 else "low"
            # Color for progress bar
            bar_color = "#166534" if val >= 70 else "#1d4ed8" if val >= 45 else "#991b1b"

            with cols[idx % 2]:
                st.markdown(
                    f"""
                    <div class="score-card">
                        <div class="score-label">
                            <span>{icon} {label}</span>
                            <span class="score-badge {badge_cls}">{val}/100</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.progress(val / 100)

    st.markdown("<br/>", unsafe_allow_html=True)


# ────────────────────────────────────────────────────────────────────────────
# Blueprint Display
# ────────────────────────────────────────────────────────────────────────────
def _render_blueprint(blueprint) -> None:
    """Render the complete blueprint with tabs, stats, score dashboard, and download."""

    # ── Success banner ─────────────────────────────────────────────────────
    error_count = len(blueprint.errors)
    sections_ok = len(blueprint.sections) - error_count
    if sections_ok == 7:
        st.markdown(
            '<div class="success-banner">'
            '<span class="sb-icon">🎉</span>'
            '<div><div class="sb-text">Startup Blueprint Generated Successfully!</div>'
            '<div class="sb-sub">All 7 sections are ready. Review each tab and download your PDF report.</div>'
            '</div></div>',
            unsafe_allow_html=True,
        )
    elif sections_ok > 0:
        st.warning(
            f"⚠️ Blueprint partially generated: {sections_ok}/7 sections completed. "
            f"{error_count} section(s) had errors."
        )

    # ── Stats Row ──────────────────────────────────────────────────────────
    wc = blueprint_word_count(blueprint.sections)
    total_words = sum(wc.values())
    read_time   = estimate_read_time(blueprint.sections)

    # ── Total Tokens ────────────────────────────────────────────────────────
    # Prefer the actual token count stored on the blueprint object.
    # blueprint.total_tokens is accumulated from each agent's watsonx.ai call
    # (input_token_count + generated_token_count from the raw API response).
    # When the API does not return usage data, each agent falls back to an
    # estimate of 1.3 × word_count, so blueprint.total_tokens is still
    # populated — it is just an approximation in that case.
    total_tokens = blueprint.total_tokens
    if total_tokens == 0:
        # Last-resort estimate in case total_tokens was never set
        # (e.g. blueprint was loaded from an older session without the field).
        # Approximation: 1.3 tokens per word across the full blueprint output.
        total_tokens = int(total_words * 1.3)
    # Also persist to session state so other parts of the UI can read it
    st.session_state["total_tokens"] = total_tokens

    col1, col2, col3, col4 = st.columns(4)
    stats = [
        (f"{sections_ok}/7",           "Sections Generated"),
        (f"{total_words:,}",           "Total Words"),
        (format_elapsed(blueprint.total_elapsed), "Generation Time"),
        # Display the total token count (actual API usage or estimate).
        (f"{total_tokens:,}",          "Total Tokens"),
    ]
    for col, (val, lbl) in zip([col1, col2, col3, col4], stats):
        with col:
            st.markdown(
                f'<div class="stat-box">'
                f'<div class="stat-value">{val}</div>'
                f'<div class="stat-label">{lbl}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    st.markdown("<br/>", unsafe_allow_html=True)

    # ── Download Button ─────────────────────────────────────────────────────
    pdf_path = st.session_state.get("pdf_path")
    if pdf_path and Path(pdf_path).exists():
        col_dl, col_info = st.columns([1, 3])
        with col_dl:
            with open(pdf_path, "rb") as f:
                st.download_button(
                    label="📥 Download PDF Report",
                    data=f.read(),
                    file_name=Path(pdf_path).name,
                    mime="application/pdf",
                    use_container_width=True,
                    type="primary",
                )
        with col_info:
            st.caption(
                f"📁 `{Path(pdf_path).name}`  ·  "
                f"{read_time}  ·  "
                f"Generated {blueprint.generated_at}"
            )

    st.markdown("---")

    # ── Score Dashboard ─────────────────────────────────────────────────────
    scores = st.session_state.get("startup_scores")
    if scores:
        _render_score_dashboard(scores)
        st.markdown("---")

    # ── Section Tabs ────────────────────────────────────────────────────────
    st.markdown("## 📋 Blueprint Sections")

    section_names = list(blueprint.sections.keys())
    tab_labels = [
        f"{SECTION_ICONS.get(s, '📄')} {s.split('&')[0].strip()}"
        for s in section_names
    ]

    if not tab_labels:
        st.warning("No sections were generated. Please verify your credentials and retry.")
        return

    tabs = st.tabs(tab_labels)

    for tab, section_name in zip(tabs, section_names):
        with tab:
            content   = blueprint.sections[section_name]
            has_error = section_name in blueprint.errors
            icon      = SECTION_ICONS.get(section_name, "📄")
            elapsed   = blueprint.agent_timings.get(section_name, 0)
            rag_badge = "🔍 RAG-enhanced" if section_name in blueprint.rag_used_by else ""

            # Section header row
            col_a, col_b = st.columns([5, 1])
            with col_a:
                st.markdown(f"### {icon} {section_name}")
                if section_name in SECTION_DESCRIPTIONS:
                    st.caption(SECTION_DESCRIPTIONS[section_name])
            with col_b:
                st.caption(f"⏱ {elapsed:.1f}s")
                if rag_badge:
                    st.caption(rag_badge)

            st.markdown("---")

            if has_error:
                st.error(
                    f"⚠️ **Generation failed for this section.**\n\n"
                    f"{blueprint.errors[section_name]}\n\n"
                    "**Tip:** Check your IBM watsonx.ai credentials and ensure the Granite model has quota available."
                )
            else:
                # Render content with left-border styling
                st.markdown(
                    '<div class="blueprint-content">',
                    unsafe_allow_html=True,
                )
                st.markdown(content)
                st.markdown("</div>", unsafe_allow_html=True)

                # Word count & expander for raw text
                word_cnt = wc.get(section_name, 0)
                with st.expander(f"📝 {word_cnt:,} words · View raw text"):
                    st.text_area(
                        label="Raw content",
                        value=content,
                        height=250,
                        disabled=True,
                        label_visibility="collapsed",
                    )

    # ── Errors summary ──────────────────────────────────────────────────────
    if blueprint.errors:
        st.markdown("---")
        with st.expander(f"⚠️ {len(blueprint.errors)} section(s) had generation errors"):
            for section, err in blueprint.errors.items():
                st.error(f"**{section}**: {err}")
            st.info(
                "**Troubleshooting:**\n"
                "- Verify your `.env` credentials\n"
                "- Ensure your watsonx.ai project has IBM Granite model access\n"
                "- Check network connectivity to the IBM Cloud region\n"
                "- Retry with a shorter startup idea description"
            )

    # ── Agent timing details ────────────────────────────────────────────────
    with st.expander("⏱️ Agent Performance Details"):
        timing_cols = st.columns(4)
        for idx, (sname, elapsed_s) in enumerate(blueprint.agent_timings.items()):
            icon = SECTION_ICONS.get(sname, "📄")
            rag  = "🔍" if sname in blueprint.rag_used_by else ""
            with timing_cols[idx % 4]:
                st.markdown(
                    f'<div class="stat-box" style="padding:0.8rem;">'
                    f'<div style="font-size:1.3rem;">{icon}</div>'
                    f'<div class="stat-value" style="font-size:1.2rem;">{elapsed_s:.1f}s</div>'
                    f'<div class="stat-label">{sname.split("&")[0].strip()} {rag}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )


# ────────────────────────────────────────────────────────────────────────────
# Welcome Screen
# ────────────────────────────────────────────────────────────────────────────
def _render_welcome() -> None:
    """Show feature cards and setup guide on the welcome screen."""

    # Sub-headline
    st.markdown(
        """
        <div style="margin-bottom:1.2rem; color:#57606a; font-size:0.97rem; line-height:1.6;">
            Enter your startup idea in the sidebar, and <strong>7 specialised AI agents</strong>
            will research, analyse, and generate a comprehensive, investor-ready
            Startup Blueprint — powered by <strong>IBM Granite</strong> on
            <strong>watsonx.ai</strong>.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### 🗂️ What VenturePilot AI Generates for You")

    features = [
        ("💡", "Business Summary & BMC",      "Full Business Model Canvas (9 blocks), UVP, problem-solution fit & feasibility analysis."),
        ("📊", "Market Analysis",             "TAM/SAM/SOM sizing, market trends, customer personas & geographic opportunity map."),
        ("⚔️",  "Competitor Analysis & SWOT", "Competitive landscape, SWOT matrix, positioning statement & differentiation strategy."),
        ("💰", "Revenue Model & Roadmap",     "Revenue streams, unit economics, 3-year projections & phased growth roadmap."),
        ("🏦", "Funding & Legal Advisory",    "Startup India/MSME schemes, DPIIT recognition, MUDRA loans, legal structure & compliance."),
        ("📣", "Marketing Strategy",          "GTM plan, digital channels, content strategy, influencer playbook & 90-day launch plan."),
        ("🎯", "Investor Pitch",              "12-slide pitch deck narrative, elevator pitch (30-sec & 2-min) & investor Q&A prep."),
    ]

    # 3-column grid
    cols = st.columns(3)
    for idx, (icon, title, desc) in enumerate(features):
        with cols[idx % 3]:
            st.markdown(
                f"""
                <div class="feature-card">
                    <span class="card-icon">{icon}</span>
                    <h4>{title}</h4>
                    <p>{desc}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<br/>", unsafe_allow_html=True)

    # ── Two-column info section ─────────────────────────────────────────────
    col_setup, col_arch = st.columns(2)

    with col_setup:
        with st.expander("🛠️ Quick Setup Guide", expanded=False):
            st.markdown(
                """
                **1. Configure IBM watsonx.ai Credentials**
                ```bash
                cp .env.example .env
                # Edit .env with your credentials:
                # IBM_API_KEY=<your-key>
                # WATSONX_PROJECT_ID=<your-project-id>
                # WATSONX_URL=https://us-south.ml.cloud.ibm.com
                ```

                **2. Install Dependencies**
                ```bash
                pip install -r requirements.txt
                ```

                **3. Run the App**
                ```bash
                streamlit run app.py
                ```

                **4. (Optional) Upload PDF Knowledge Base**
                Upload startup guides, industry reports, or government scheme PDFs
                via the sidebar to enable RAG-enhanced responses.
                """
            )

    with col_arch:
        with st.expander("🤖 Multi-Agent Architecture", expanded=False):
            st.markdown(
                """
                VenturePilot uses **7 specialised IBM Granite agents**, each an expert in their domain:

                | # | Agent | Focus |
                |---|-------|-------|
                | 1 | Idea Analysis | BMC, UVP, feasibility |
                | 2 | Market Research | TAM/SAM/SOM, trends |
                | 3 | Competitor Analysis | SWOT, landscape |
                | 4 | Business Model | Revenue, economics |
                | 5 | Funding Advisor | Schemes, legal |
                | 6 | Marketing Strategy | GTM, 90-day plan |
                | 7 | Pitch Generator | Investor deck |

                Each agent uses **ChromaDB RAG** to retrieve relevant context
                from your uploaded PDFs before querying **IBM Granite**.
                """
            )

    # ── RAG info ───────────────────────────────────────────────────────────
    with st.expander("📚 RAG Knowledge Base — Recommended PDFs"):
        st.markdown(
            """
            Upload the following PDFs in the sidebar to maximise response quality:

            - **Startup India DPIIT** recognition & benefits guide
            - **MSME** registration and scheme documents
            - **Industry-specific** market reports
            - **MUDRA** loan application guides
            - Government grant scheme eligibility PDFs
            - Your own business plan drafts

            **How RAG works:**
            1. PDFs are chunked (1,000 chars, 150 overlap)
            2. Chunks are embedded using `all-MiniLM-L6-v2` locally
            3. Vectors stored in **ChromaDB** (persistent on disk)
            4. Each agent retrieves the **top-5 most relevant** chunks
            5. Retrieved context is prepended to the IBM Granite prompt
            """
        )


# ────────────────────────────────────────────────────────────────────────────
# Main App
# ────────────────────────────────────────────────────────────────────────────
def main() -> None:
    _init_session()
    _inject_css()

    # ── Sidebar ───────────────────────────────────────────────────────────
    inputs = _render_sidebar()

    # ── Hero banner ───────────────────────────────────────────────────────
    st.markdown(
        """
        <div class="hero-banner">
            <div class="hero-tagline">✨ AI-Powered Startup Intelligence</div>
            <h1>🚀 VenturePilot AI</h1>
            <p>Transform your startup idea into a complete, investor-ready blueprint in minutes.</p>
            <p style="font-size:0.85rem; opacity:0.7; margin-top:0.5rem;">
                Powered by IBM Granite &nbsp;·&nbsp; watsonx.ai &nbsp;·&nbsp;
                ChromaDB RAG &nbsp;·&nbsp; 7 Specialised AI Agents
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Notification placeholder — sits here, just below the hero banner ──
    # Written into by _run_blueprint_generation() so the "running" banner
    # appears at the top of the page the instant the button is clicked.
    notify_placeholder = st.empty()

    # ── Credential warning ────────────────────────────────────────────────
    creds_ok, creds_msg = validate_credentials()
    if not creds_ok:
        st.markdown(
            f"""
            <div class="cred-warning">
                <strong>⚠️ IBM watsonx.ai credentials not configured</strong><br/>
                <span style="font-size:0.88rem;">{creds_msg}</span><br/><br/>
                Create a <code>.env</code> file from <code>.env.example</code> and fill in your
                <code>IBM_API_KEY</code>, <code>WATSONX_PROJECT_ID</code>, and
                <code>WATSONX_URL</code>, then restart the app.
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("<br/>", unsafe_allow_html=True)

    # ── Welcome screen ────────────────────────────────────────────────────
    if not st.session_state["blueprint"] and not st.session_state["generation_in_progress"]:
        _render_welcome()

    # ── Handle form submission ────────────────────────────────────────────
    if inputs:
        is_valid, validation_errors = validate_startup_inputs(inputs)
        if not is_valid:
            for err in validation_errors:
                st.error(f"❌ {err}")
        elif not creds_ok:
            st.error(
                "❌ Cannot generate blueprint: IBM watsonx.ai credentials are missing. "
                "Please configure your `.env` file and restart the app."
            )
        else:
            _run_blueprint_generation(inputs, notify_placeholder=notify_placeholder)
            st.rerun()  # Refresh to display blueprint in read-only mode

    # ── Display blueprint ─────────────────────────────────────────────────
    if st.session_state["blueprint"]:
        _render_blueprint(st.session_state["blueprint"])

    # ── Footer ────────────────────────────────────────────────────────────
    st.markdown(
        f"""
        <div class="app-footer">
            VenturePilot AI v{APP_VERSION} &nbsp;·&nbsp;
            Built with IBM watsonx.ai &amp; IBM Granite &nbsp;·&nbsp;
            ChromaDB RAG &nbsp;·&nbsp; ReportLab PDF &nbsp;·&nbsp; Streamlit<br/>
            <span style="font-size:0.68rem; opacity:0.7;">
                For informational purposes only. Not financial or legal advice.
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ────────────────────────────────────────────────────────────────────────────
# Entry point
# ────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()
