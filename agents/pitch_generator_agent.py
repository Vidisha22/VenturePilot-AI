"""
agents/pitch_generator_agent.py
────────────────────────────────
Agent 7 – Pitch Generator

Generates:
  • Investor Pitch Deck narrative (all 12 slides)
  • Elevator Pitch (60 seconds)
  • One-pager executive summary
  • Key talking points for Q&A
"""

from __future__ import annotations

from typing import Any, Dict
from agents.base_agent import BaseAgent


class PitchGeneratorAgent(BaseAgent):

    name = "Pitch Generator Agent"
    description = "Crafts a compelling investor pitch deck narrative and elevator pitch."

    def _rag_query(self, inputs: Dict[str, Any]) -> str:
        return (
            f"investor pitch deck startup fundraising "
            f"{inputs.get('industry', '')} {inputs.get('idea', '')}"
        )

    def _build_prompt(self, inputs: Dict[str, Any]) -> str:
        context = self._format_context(inputs)
        return f"""You are a world-class pitch coach and venture storyteller who has helped startups raise over $500M collectively.

## Startup Context
{context}

## Your Task
Produce a compelling **Investor Pitch Package** with the following sections:

### 1. Elevator Pitch (60-Second Version)
Write a crisp, compelling 150–200 word elevator pitch that covers:
- Hook (attention-grabbing opening)
- Problem + scale
- Solution + UVP
- Traction (or market opportunity if pre-traction)
- The ask

### 2. Pitch Deck Narrative (12 Slides)

**Slide 1 – Cover**
- Company name, tagline, founder name, date
- Suggested visual

**Slide 2 – Problem**
- The pain point (make it visceral and relatable)
- Who suffers from it and at what scale
- Why current solutions fail

**Slide 3 – Solution**
- Clear, visual description of the product/service
- How it solves the problem differently
- Demo or product screenshot description

**Slide 4 – Market Opportunity**
- TAM / SAM / SOM with source logic
- Market growth rate
- "Why now" narrative

**Slide 5 – Business Model**
- Revenue streams explained simply
- Pricing model and average deal size
- Path to profitability

**Slide 6 – Traction**
- Key metrics achieved (or milestones if pre-launch)
- Customer logos / testimonials
- Month-over-month growth signal

**Slide 7 – Product Roadmap**
- Current state vs. 12-month vision
- Key feature releases
- Technology differentiation

**Slide 8 – Go-to-Market Strategy**
- Primary GTM motion
- Customer acquisition channels
- First 100 customers strategy

**Slide 9 – Competitive Landscape**
- Competitive matrix (feature comparison)
- Why you win
- Defensibility/moat

**Slide 10 – Team**
- Founders and key hires
- Relevant experience and credibility
- Advisory board (if any)

**Slide 11 – Financials**
- 3-year revenue projection
- Key assumptions
- Unit economics snapshot (CAC, LTV, Gross Margin)

**Slide 12 – The Ask**
- Funding amount sought: ₹{inputs.get('budget', 'TBD')} equivalent
- Use of funds (pie chart description)
- Milestones this round will unlock
- Contact information

### 3. One-Page Executive Summary
Write a professional one-page summary suitable for emailing to investors covering:
Problem, Solution, Market, Business Model, Traction, Team, and the Ask.

### 4. Anticipated Investor Q&A
Prepare answers for the top 10 tough investor questions:
1. Why will you win? 
2. What's your moat?
3. Why is now the right time?
4. How do you plan to scale?
5. What are your unit economics?
6. Who are your competitors and how are you different?
7. What's your customer acquisition strategy?
8. How will you use this funding?
9. What are the key risks?
10. What does the team bring that others don't?

Write with conviction and specificity. Investors fund founders, not just ideas.
"""
