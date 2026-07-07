"""
core/watsonx_client.py
───────────────────────
Thin wrapper around ibm-watsonx-ai that exposes a single
`generate(prompt) -> str` interface used by all agents.

Features
────────
• Lazy initialisation – client is created on first call.
• Automatic IAM token refresh handled by the SDK.
• Retry logic with exponential back-off (tenacity).
• Structured logging for every request/response.
• Token usage extraction from raw API responses (input + output tokens).
"""

from __future__ import annotations

import logging
import time
from functools import lru_cache
from typing import Optional

from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

from config.settings import (
    IBM_API_KEY,
    WATSONX_URL,
    WATSONX_PROJECT_ID,
    GRANITE_MODEL_ID,
    GRANITE_PARAMS,
    validate_credentials,
)

logger = logging.getLogger(__name__)


# ── SDK Imports (graceful fallback for offline / test environments) ──────────
try:
    from ibm_watsonx_ai import APIClient, Credentials
    from ibm_watsonx_ai.foundation_models import ModelInference
    from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

    _SDK_AVAILABLE = True
except ImportError:  # pragma: no cover
    _SDK_AVAILABLE = False
    logger.warning(
        "ibm-watsonx-ai SDK not installed. "
        "Install via: pip install ibm-watsonx-ai"
    )


# ────────────────────────────────────────────────────────────────────────────
# WatsonxClient
# ────────────────────────────────────────────────────────────────────────────
class WatsonxClient:
    """
    Singleton-style client for IBM watsonx.ai / Granite 4.0 Instruct.

    Usage
    ─────
        client = WatsonxClient()
        response = client.generate("Explain the lean startup methodology.")
    """

    _instance: Optional["WatsonxClient"] = None

    def __new__(cls) -> "WatsonxClient":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialised = False
        return cls._instance

    # ── Initialisation ───────────────────────────────────────────────────────
    def _init(self) -> None:
        """Lazily initialise the SDK client and ModelInference object."""
        if self._initialised:
            return

        ok, msg = validate_credentials()
        if not ok:
            raise EnvironmentError(
                f"[WatsonxClient] {msg}\n"
                "Please set the required variables in your .env file."
            )

        if not _SDK_AVAILABLE:
            raise ImportError(
                "ibm-watsonx-ai is not installed. "
                "Run: pip install ibm-watsonx-ai"
            )

        logger.info(
            "[WatsonxClient] Connecting to %s with model %s",
            WATSONX_URL,
            GRANITE_MODEL_ID,
        )

        credentials = Credentials(
            url=WATSONX_URL,
            api_key=IBM_API_KEY,
        )

        self._model = ModelInference(
            model_id=GRANITE_MODEL_ID,
            credentials=credentials,
            project_id=WATSONX_PROJECT_ID,
            params=GRANITE_PARAMS,
        )

        self._initialised = True
        logger.info("[WatsonxClient] Initialised successfully.")

    # ── Public API ───────────────────────────────────────────────────────────
    @retry(
        retry=retry_if_exception_type(Exception),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    def generate(
        self,
        prompt: str,
        max_new_tokens: Optional[int] = None,
    ) -> str:
        """
        Generate text from IBM Granite 4.0 Instruct.

        Parameters
        ──────────
        prompt          : The full prompt string to send to the model.
        max_new_tokens  : Override the default token limit if needed.

        Returns
        ───────
        Generated text as a plain Python string.
        """
        # Delegate to generate_with_tokens and discard the token count
        return self.generate_with_tokens(prompt, max_new_tokens)[0]

    @retry(
        retry=retry_if_exception_type(Exception),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    def generate_with_tokens(
        self,
        prompt: str,
        max_new_tokens: Optional[int] = None,
    ) -> tuple[str, int]:
        """
        Generate text and return both the text and the total token count.

        The token count is sourced from the raw API response when available
        (input_tokens + generated_tokens).  If the SDK returns a plain string
        (offline / test mode) the count falls back to an estimate:
            estimated_tokens ≈ 1.3 × word_count  (industry rule-of-thumb)

        Parameters
        ──────────
        prompt          : The full prompt string to send to the model.
        max_new_tokens  : Override the default token limit if needed.

        Returns
        ───────
        (generated_text: str, total_tokens: int)
        """
        self._init()

        # Optionally override token limit per request
        override_params = {}
        if max_new_tokens:
            override_params[GenParams.MAX_NEW_TOKENS] = max_new_tokens

        start = time.perf_counter()
        try:
            # ── Request the raw response dict so we can read token usage ──
            raw = self._model.generate(
                prompt=prompt,
                params=override_params if override_params else None,
            )
        except Exception as exc:
            logger.error("[WatsonxClient] Generation failed: %s", exc)
            raise

        elapsed = time.perf_counter() - start

        # ── Extract generated text ────────────────────────────────────────
        # The raw response structure from ibm-watsonx-ai SDK:
        #   raw["results"][0]["generated_text"]
        # If the SDK returns a plain string instead (e.g. in mock/test mode),
        # fall back gracefully.
        if isinstance(raw, dict):
            results = raw.get("results", [])
            generated_text = (
                results[0].get("generated_text", "") if results else ""
            )
        else:
            generated_text = str(raw)

        # ── Extract token counts from the API response ────────────────────
        # The watsonx.ai API returns per-result token usage under:
        #   raw["results"][0]["input_token_count"]   – prompt tokens consumed
        #   raw["results"][0]["generated_token_count"] – output tokens produced
        # We sum both to get the true end-to-end total for this call.
        total_tokens = 0
        if isinstance(raw, dict):
            results = raw.get("results", [])
            if results:
                input_tokens     = results[0].get("input_token_count", 0)
                generated_tokens = results[0].get("generated_token_count", 0)
                total_tokens = int(input_tokens) + int(generated_tokens)

        if total_tokens == 0:
            # ── Fallback: estimate when API does not return token counts ──
            # Approximation: ~1.3 tokens per word (accounts for sub-word
            # tokenisation typical of BPE tokenisers used by Granite).
            word_count   = len(generated_text.split())
            total_tokens = int(word_count * 1.3)
            logger.debug(
                "[WatsonxClient] Token count not in API response; "
                "estimated %d tokens from %d words (×1.3).",
                total_tokens, word_count,
            )
        else:
            logger.debug(
                "[WatsonxClient] API token usage — input: %d, generated: %d, total: %d",
                input_tokens, generated_tokens, total_tokens,
            )

        logger.debug(
            "[WatsonxClient] Generated %d chars in %.2fs | tokens: %d",
            len(generated_text),
            elapsed,
            total_tokens,
        )
        return generated_text.strip(), total_tokens

    def health_check(self) -> dict:
        """Verify connectivity and return a status dict."""
        try:
            self._init()
            test = self.generate(
                "Say exactly: WATSONX_OK", max_new_tokens=10
            )
            return {"status": "ok", "model": GRANITE_MODEL_ID, "response": test}
        except Exception as exc:
            return {"status": "error", "error": str(exc)}


# ── Module-level singleton helper ────────────────────────────────────────────
def get_watsonx_client() -> WatsonxClient:
    """Return the shared WatsonxClient singleton."""
    return WatsonxClient()
