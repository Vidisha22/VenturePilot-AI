"""
config/settings.py
──────────────────
Central configuration loader for VenturePilot AI.
Reads all credentials and app settings from environment variables
(populated via a .env file using python-dotenv).
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# ── Load .env file from project root ────────────────────────────────────────
_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(_ROOT / ".env", override=False)


# ────────────────────────────────────────────────────────────────────────────
# IBM watsonx.ai
# ────────────────────────────────────────────────────────────────────────────
IBM_API_KEY: str = os.getenv("IBM_API_KEY", "")
WATSONX_PROJECT_ID: str = os.getenv("WATSONX_PROJECT_ID", "")
WATSONX_URL: str = os.getenv(
    "WATSONX_URL", "https://us-south.ml.cloud.ibm.com"
)

# IBM Granite 4.0 Instruct model
GRANITE_MODEL_ID: str = os.getenv(
    "GRANITE_MODEL_ID", "meta-llama/llama-3-3-70b-instruct"
)

# ── Model generation parameters ─────────────────────────────────────────────
GRANITE_PARAMS: dict = {
    "max_new_tokens": 2048,
    "min_new_tokens": 50,
    "temperature": 0.7,
    "top_p": 0.95,
    "top_k": 50,
    "repetition_penalty": 1.1,
    "stop_sequences": [],
}

# ────────────────────────────────────────────────────────────────────────────
# ChromaDB / RAG
# ────────────────────────────────────────────────────────────────────────────
CHROMA_PERSIST_DIR: str = os.getenv(
    "CHROMA_PERSIST_DIR", str(_ROOT / "data" / "chroma_db")
)
CHROMA_COLLECTION_NAME: str = os.getenv(
    "CHROMA_COLLECTION_NAME", "venturepilot_rag"
)

# Text-splitting settings for RAG ingestion
CHUNK_SIZE: int = 1000
CHUNK_OVERLAP: int = 150
RAG_TOP_K: int = 5          # number of context chunks retrieved per query

# ────────────────────────────────────────────────────────────────────────────
# Application Paths
# ────────────────────────────────────────────────────────────────────────────
APP_TITLE: str = os.getenv("APP_TITLE", "VenturePilot AI")
REPORT_OUTPUT_DIR: str = os.getenv(
    "REPORT_OUTPUT_DIR", str(_ROOT / "data" / "reports")
)
UPLOAD_DIR: str = os.getenv(
    "UPLOAD_DIR", str(_ROOT / "data" / "uploads")
)

# Ensure directories exist at import time
for _dir in [CHROMA_PERSIST_DIR, REPORT_OUTPUT_DIR, UPLOAD_DIR]:
    Path(_dir).mkdir(parents=True, exist_ok=True)


# ────────────────────────────────────────────────────────────────────────────
# Validation helper
# ────────────────────────────────────────────────────────────────────────────
def validate_credentials() -> tuple[bool, str]:
    """Return (ok, message) after checking mandatory credentials."""
    missing = []
    if not IBM_API_KEY:
        missing.append("IBM_API_KEY")
    if not WATSONX_PROJECT_ID:
        missing.append("WATSONX_PROJECT_ID")
    if not WATSONX_URL:
        missing.append("WATSONX_URL")
    if missing:
        return False, f"Missing environment variables: {', '.join(missing)}"
    return True, "Credentials OK"
