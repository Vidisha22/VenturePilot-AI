"""
agents/base_agent.py
─────────────────────
Abstract base class for all VenturePilot AI agents.

Every specialised agent inherits from BaseAgent and only needs to:
  1. Define `name` and `description` class attributes.
  2. Implement the `_build_prompt(inputs)` method.

The `run(inputs)` method handles:
  • RAG context retrieval & prompt augmentation
  • IBM Granite generation via WatsonxClient
  • Uniform error handling and logging
"""

from __future__ import annotations

import logging
import time
from abc import ABC, abstractmethod
from typing import Any, Dict

from core.watsonx_client import get_watsonx_client
from core.rag_engine import get_rag_engine

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    Abstract base for all VenturePilot AI agents.

    Subclasses must set
    ───────────────────
    name        : Human-readable agent name (used in logs and UI).
    description : One-line description of the agent's responsibility.
    """

    name: str = "BaseAgent"
    description: str = "Generic agent"

    def __init__(self) -> None:
        self._llm = get_watsonx_client()
        self._rag = get_rag_engine()

    # ── Abstract interface ────────────────────────────────────────────────────
    @abstractmethod
    def _build_prompt(self, inputs: Dict[str, Any]) -> str:
        """
        Construct the full prompt to send to IBM Granite.

        Parameters
        ──────────
        inputs : Dictionary of startup context fields.

        Returns
        ───────
        Prompt string.
        """
        ...

    def _rag_query(self, inputs: Dict[str, Any]) -> str:
        """
        Return a short query string used for RAG retrieval.
        Override in subclasses for specialised queries.
        """
        return (
            f"{inputs.get('idea', '')} "
            f"{inputs.get('industry', '')} "
            f"startup {self.name}"
        )

    # ── Public run interface ──────────────────────────────────────────────────
    def run(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute this agent and return a result dictionary.

        Parameters
        ──────────
        inputs : Startup context dictionary. Expected keys:
                   idea, industry, target_audience, budget,
                   location  (all strings)

        Returns
        ───────
        {
            "agent"       : str   – agent name,
            "output"      : str   – generated text,
            "elapsed"     : float – wall-clock seconds,
            "rag_used"    : bool  – whether RAG context was injected,
            "token_count" : int   – total tokens (input + output) from the
                                    API response, or an estimate (×1.3 words)
                                    when the API does not return usage data,
            "error"       : str | None
        }
        """
        logger.info("[%s] Starting …", self.name)
        start = time.perf_counter()

        try:
            # 1. Build base prompt
            base_prompt = self._build_prompt(inputs)

            # 2. Augment with RAG context if documents are available
            rag_query = self._rag_query(inputs)
            augmented_prompt = self._rag.build_rag_prompt(rag_query, base_prompt)
            rag_used = augmented_prompt != base_prompt

            # 3. Generate with IBM Granite — use generate_with_tokens() so we
            #    capture actual API token usage (input + output counts).
            output, token_count = self._llm.generate_with_tokens(augmented_prompt)

            elapsed = time.perf_counter() - start
            logger.info(
                "[%s] Completed in %.2fs (RAG=%s, tokens=%d)",
                self.name, elapsed, rag_used, token_count,
            )

            return {
                "agent":       self.name,
                "output":      output,
                "elapsed":     round(elapsed, 2),
                "rag_used":    rag_used,
                "token_count": token_count,
                "error":       None,
            }

        except Exception as exc:
            elapsed = time.perf_counter() - start
            logger.error("[%s] Failed after %.2fs: %s", self.name, elapsed, exc)
            return {
                "agent":       self.name,
                "output":      "",
                "elapsed":     round(elapsed, 2),
                "rag_used":    False,
                "token_count": 0,
                "error":       str(exc),
            }

    # ── Utility helpers available to all agents ───────────────────────────────
    @staticmethod
    def _format_context(inputs: Dict[str, Any]) -> str:
        """Return a formatted startup context block for prompt injection."""
        return (
            f"Startup Idea    : {inputs.get('idea', 'N/A')}\n"
            f"Industry        : {inputs.get('industry', 'N/A')}\n"
            f"Target Audience : {inputs.get('target_audience', 'N/A')}\n"
            f"Budget          : {inputs.get('budget', 'N/A')}\n"
            f"Location        : {inputs.get('location', 'N/A')}\n"
        )
