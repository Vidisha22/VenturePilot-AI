"""
agents/market_research_agent.py
────────────────────────────────
Agent 2 – Market Research

Generates:
  • Market Size (TAM / SAM / SOM)
  • Market Trends
  • Target Customer Persona
  • Geographic Opportunity
"""

from __future__ import annotations

from typing import Any, Dict
from agents.base_agent import BaseAgent


class MarketResearchAgent(BaseAgent):

    name = "Market Research Agent"
    description = "Analyses market size, trends, and target customer personas."

    def _rag_query(self, inputs: Dict[str, Any]) -> str:
        return (
            f"market research market size trends customer persona "
            f"{inputs.get('industry', '')} {inputs.get('location', '')}"
        )

    def _build_prompt(self, inputs: Dict[str, Any]) -> str:
        context = self._format_context(inputs)
        return f"""You are an expert market research analyst with deep expertise in emerging markets and startup ecosystems.

## Startup Context
{context}

## Your Task
Produce a detailed **Market Research Report** with the following sections:

### 1. Market Overview
- Describe the current state of the {inputs.get('industry', 'target')} industry
- Key market drivers and catalysts
- Market maturity stage

### 2. Market Size Analysis
Provide estimates for:
- **TAM (Total Addressable Market)**: Global/national market size
- **SAM (Serviceable Addressable Market)**: Relevant market segment
- **SOM (Serviceable Obtainable Market)**: Realistic near-term capture
Include reasoning for your estimates.

### 3. Key Market Trends (Top 5)
For each trend:
- Trend name and description
- Impact on this startup (Positive / Neutral / Negative)
- Strategic implication

### 4. Target Customer Persona
Create 2 detailed customer personas:
- Name, age, occupation, income range
- Goals and motivations
- Pain points
- Buying behavior
- Preferred channels

### 5. Geographic Market Analysis
- Opportunity in {inputs.get('location', 'the target location')}
- Local market dynamics
- Regulatory environment overview
- Recommended expansion path

### 6. Market Entry Timing
- Is this the right time to enter? Justify with 3 reasons.
- Key risks of early vs. late entry

Be data-driven, specific, and actionable. Use realistic figures.
"""
