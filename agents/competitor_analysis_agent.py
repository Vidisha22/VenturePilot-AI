"""
agents/competitor_analysis_agent.py
─────────────────────────────────────
Agent 3 – Competitor Analysis

Generates:
  • Competitive Landscape
  • Direct & Indirect Competitors
  • SWOT Analysis
  • Competitive Advantage Strategy
"""

from __future__ import annotations

from typing import Any, Dict
from agents.base_agent import BaseAgent


class CompetitorAnalysisAgent(BaseAgent):

    name = "Competitor Analysis Agent"
    description = "Maps the competitive landscape and performs SWOT analysis."

    def _rag_query(self, inputs: Dict[str, Any]) -> str:
        return (
            f"competitor analysis SWOT competitive landscape "
            f"{inputs.get('industry', '')} startups"
        )

    def _build_prompt(self, inputs: Dict[str, Any]) -> str:
        context = self._format_context(inputs)
        return f"""You are a competitive intelligence expert specialising in startup ecosystems and strategic positioning.

## Startup Context
{context}

## Your Task
Produce a comprehensive **Competitor Analysis Report** with the following sections:

### 1. Competitive Landscape Overview
- Describe the overall competitive environment in the {inputs.get('industry', 'target')} space
- Market concentration (fragmented / consolidated)
- Main competitive dynamics

### 2. Direct Competitors (Top 3–5)
For each competitor provide:
| Field | Details |
|-------|---------|
| Name | |
| Founded / HQ | |
| Funding raised | |
| Key product/service | |
| Strengths | |
| Weaknesses | |
| Pricing model | |

### 3. Indirect Competitors & Substitutes
- List 3–4 indirect competitors or substitute solutions
- Explain why customers might choose them instead

### 4. SWOT Analysis (for this startup)
**Strengths** (internal positives) – list 4–5 points
**Weaknesses** (internal negatives) – list 4–5 points
**Opportunities** (external positives) – list 4–5 points
**Threats** (external negatives) – list 4–5 points

### 5. Competitive Advantage Strategy
- Identify the startup's primary competitive moat (cost / differentiation / niche)
- Recommend 3 tactical moves to strengthen competitive position
- Key metrics to track competitive health

### 6. Positioning Statement
Write a positioning statement using the format:
"For [target customer] who [need], [startup name] is the [category] that [benefit], unlike [alternative]."

Be specific. Reference real companies where applicable.
"""
