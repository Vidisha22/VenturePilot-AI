"""
agents/orchestrator.py
───────────────────────
Multi-Agent Orchestrator for VenturePilot AI.

Coordinates all 7 specialised agents and assembles the final
Startup Blueprint. Supports:
  • Sequential execution (default, most reliable)
  • Per-agent streaming status updates via callbacks
  • Partial-result recovery (failed agents return an error message
    rather than crashing the entire blueprint)
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from agents.idea_analysis_agent import IdeaAnalysisAgent
from agents.market_research_agent import MarketResearchAgent
from agents.competitor_analysis_agent import CompetitorAnalysisAgent
from agents.business_model_agent import BusinessModelAgent
from agents.funding_advisor_agent import FundingAdvisorAgent
from agents.marketing_strategy_agent import MarketingStrategyAgent
from agents.pitch_generator_agent import PitchGeneratorAgent

logger = logging.getLogger(__name__)


# ────────────────────────────────────────────────────────────────────────────
# Blueprint data model
# ────────────────────────────────────────────────────────────────────────────
@dataclass
class StartupBlueprint:
    """Holds all generated sections of the Startup Blueprint."""

    # Startup inputs
    idea: str = ""
    industry: str = ""
    target_audience: str = ""
    budget: str = ""
    location: str = ""

    # Agent outputs (keyed by section name)
    sections: Dict[str, str] = field(default_factory=dict)

    # Execution metadata
    agent_timings: Dict[str, float] = field(default_factory=dict)
    rag_used_by: List[str] = field(default_factory=list)
    errors: Dict[str, str] = field(default_factory=dict)
    total_elapsed: float = 0.0
    generated_at: str = ""

    # ── Token usage ───────────────────────────────────────────────────────────
    # Sum of token counts reported by all agents (input + output per call).
    # Sourced from the raw watsonx.ai API response; falls back to an estimate
    # of 1.3 × total_words when the API does not return usage data.
    total_tokens: int = 0

    def is_complete(self) -> bool:
        """Returns True if all expected sections are present without errors."""
        return len(self.errors) == 0 and len(self.sections) == 7

    def summary(self) -> dict:
        return {
            "sections_generated": len(self.sections),
            "sections_with_errors": len(self.errors),
            "rag_used_by": self.rag_used_by,
            "total_elapsed_sec": self.total_elapsed,
            "total_tokens": self.total_tokens,
        }


# ────────────────────────────────────────────────────────────────────────────
# Orchestrator
# ────────────────────────────────────────────────────────────────────────────

# Registry of all agents with their output section name
AGENT_REGISTRY = [
    ("Business Summary & BMC",          IdeaAnalysisAgent),
    ("Market Analysis",                  MarketResearchAgent),
    ("Competitor Analysis & SWOT",       CompetitorAnalysisAgent),
    ("Revenue Model & Growth Roadmap",   BusinessModelAgent),
    ("Funding & Legal Advisory",         FundingAdvisorAgent),
    ("Marketing Strategy",               MarketingStrategyAgent),
    ("Investor Pitch",                   PitchGeneratorAgent),
]


class BlueprintOrchestrator:
    """
    Orchestrates the multi-agent pipeline to generate a full Startup Blueprint.

    Usage
    ─────
        orchestrator = BlueprintOrchestrator()
        blueprint = orchestrator.run(inputs, on_progress=callback)
    """

    def __init__(self) -> None:
        # Instantiate all agents once (they share the same LLM singleton)
        self._agents = [
            (section_name, agent_cls())
            for section_name, agent_cls in AGENT_REGISTRY
        ]
        logger.info(
            "[Orchestrator] Initialised with %d agents.", len(self._agents)
        )

    def run(
        self,
        inputs: Dict[str, Any],
        on_progress: Optional[Callable[[str, int, int], None]] = None,
    ) -> StartupBlueprint:
        """
        Run all agents sequentially and return a completed StartupBlueprint.

        Parameters
        ──────────
        inputs      : Dict with keys: idea, industry, target_audience, budget, location
        on_progress : Optional callback(section_name, current_step, total_steps)
                      called before each agent runs – used to update the UI.

        Returns
        ───────
        StartupBlueprint with all sections populated.
        """
        from datetime import datetime

        blueprint = StartupBlueprint(
            idea=inputs.get("idea", ""),
            industry=inputs.get("industry", ""),
            target_audience=inputs.get("target_audience", ""),
            budget=inputs.get("budget", ""),
            location=inputs.get("location", ""),
            generated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        )

        total = len(self._agents)
        overall_start = time.perf_counter()

        logger.info("[Orchestrator] Starting blueprint generation for: '%s'", inputs.get("idea", ""))

        for step_idx, (section_name, agent) in enumerate(self._agents, 1):
            # Notify UI/callback
            if on_progress:
                try:
                    on_progress(section_name, step_idx, total)
                except Exception:
                    pass  # Never crash the pipeline due to a UI callback error

            logger.info(
                "[Orchestrator] (%d/%d) Running %s …", step_idx, total, agent.name
            )

            result = agent.run(inputs)

            if result["error"]:
                logger.warning(
                    "[Orchestrator] Agent '%s' failed: %s",
                    agent.name,
                    result["error"],
                )
                blueprint.sections[section_name] = (
                    f"⚠️ This section could not be generated.\n\n"
                    f"**Error:** {result['error']}\n\n"
                    f"Please check your IBM watsonx.ai credentials and retry."
                )
                blueprint.errors[section_name] = result["error"]
            else:
                blueprint.sections[section_name] = result["output"]

            blueprint.agent_timings[section_name] = result["elapsed"]
            if result["rag_used"]:
                blueprint.rag_used_by.append(section_name)

            # ── Accumulate token usage across all agents ──────────────────
            # Each agent returns the token count from its watsonx.ai call.
            blueprint.total_tokens += result.get("token_count", 0)

        blueprint.total_elapsed = round(time.perf_counter() - overall_start, 2)

        logger.info(
            "[Orchestrator] Blueprint complete in %.2fs. Sections: %d, Errors: %d",
            blueprint.total_elapsed,
            len(blueprint.sections),
            len(blueprint.errors),
        )
        return blueprint

    @staticmethod
    def get_agent_names() -> List[str]:
        """Return list of all agent names for display purposes."""
        return [cls.name for _, cls in AGENT_REGISTRY]

    @staticmethod
    def get_section_names() -> List[str]:
        """Return list of all section names in generation order."""
        return [section for section, _ in AGENT_REGISTRY]
