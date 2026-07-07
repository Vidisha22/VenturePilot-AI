"""
agents/idea_analysis_agent.py
──────────────────────────────
Agent 1 – Idea Analysis

Generates:
  • Business Summary
  • Unique Value Proposition (UVP)
  • Problem / Solution fit
  • Business Model Canvas (BMC)
"""

from __future__ import annotations

from typing import Any, Dict
from agents.base_agent import BaseAgent


class IdeaAnalysisAgent(BaseAgent):

    name = "Idea Analysis Agent"
    description = "Analyses the startup idea and produces a Business Summary and Business Model Canvas."

    def _rag_query(self, inputs: Dict[str, Any]) -> str:
        return (
            f"business model canvas startup idea analysis "
            f"{inputs.get('idea', '')} {inputs.get('industry', '')}"
        )

    def _build_prompt(self, inputs: Dict[str, Any]) -> str:
        context = self._format_context(inputs)
        return f"""You are a seasoned startup strategist and business analyst with 20+ years of experience.

## Startup Context
{context}

## Your Task
Produce a comprehensive **Idea Analysis Report** with the following clearly labelled sections:

### 1. Executive Business Summary
Write a 3–4 paragraph executive summary covering:
- Core problem being solved
- The proposed solution
- Why now (market timing)
- Brief overview of the business

### 2. Unique Value Proposition (UVP)
Craft a single compelling UVP sentence and explain it in 2–3 sentences.

### 3. Problem–Solution Fit
- Describe the pain point in detail
- Explain how this startup solves it better than existing alternatives

### 4. Business Model Canvas
Fill in all 9 blocks of the Business Model Canvas:
- **Customer Segments**: Who are the customers?
- **Value Propositions**: What value is delivered?
- **Channels**: How are customers reached?
- **Customer Relationships**: How is the relationship maintained?
- **Revenue Streams**: How does the business earn money?
- **Key Resources**: What assets are required?
- **Key Activities**: What must the business do?
- **Key Partnerships**: Who are key partners/suppliers?
- **Cost Structure**: What are the major costs?

### 5. Feasibility Assessment
Rate feasibility (Low / Medium / High) for:
- Technical feasibility
- Market feasibility
- Financial feasibility
Provide a 2-sentence justification for each.

Write in a professional, structured format. Be specific and actionable. Avoid generic statements.
"""
