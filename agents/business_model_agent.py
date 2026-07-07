"""
agents/business_model_agent.py
───────────────────────────────
Agent 4 – Business Model

Generates:
  • Revenue Model Options
  • Pricing Strategy
  • Unit Economics
  • Growth Roadmap (12 / 24 / 36 months)
  • Risk Analysis
"""

from __future__ import annotations

from typing import Any, Dict
from agents.base_agent import BaseAgent


class BusinessModelAgent(BaseAgent):

    name = "Business Model Agent"
    description = "Designs the revenue model, unit economics, and growth roadmap."

    def _rag_query(self, inputs: Dict[str, Any]) -> str:
        return (
            f"revenue model pricing strategy unit economics growth roadmap "
            f"{inputs.get('industry', '')} startup"
        )

    def _build_prompt(self, inputs: Dict[str, Any]) -> str:
        context = self._format_context(inputs)
        return f"""You are a business model expert and financial strategist with experience advising 100+ startups.

## Startup Context
{context}

## Your Task
Produce a detailed **Business Model & Revenue Report** with the following sections:

### 1. Revenue Model Options
Evaluate 3 revenue model options suitable for this startup:
For each model:
- Model name (e.g., SaaS subscription, marketplace commission, freemium)
- How it works for this specific startup
- Pros and cons
- Recommended implementation timeline

**Recommended Model**: State which model to start with and why.

### 2. Pricing Strategy
- Recommend a specific pricing structure with price points
- Justify based on budget (₹{inputs.get('budget', 'available budget')}) and target audience
- Competitor price benchmarking
- Freemium / trial strategy if applicable

### 3. Unit Economics
Estimate and explain:
- **Customer Acquisition Cost (CAC)**: How much to acquire one customer
- **Lifetime Value (LTV)**: Expected revenue per customer over their lifecycle
- **LTV:CAC Ratio**: Target ratio and current estimate
- **Gross Margin**: Expected % and improvement path
- **Payback Period**: Months to recover CAC

### 4. Financial Projections (Simplified)
Provide a 3-year projection table:
| Year | Revenue | Customers | Gross Margin | EBITDA |
|------|---------|-----------|--------------|--------|
| Y1   |         |           |              |        |
| Y2   |         |           |              |        |
| Y3   |         |           |              |        |

### 5. Growth Roadmap
**Phase 1 – Validation (0–6 months)**
- Key milestones
- Core team needed
- MVP features

**Phase 2 – Growth (6–18 months)**
- Scale activities
- Key hires
- Target metrics

**Phase 3 – Scale (18–36 months)**
- Expansion strategy
- Geographic / product expansion
- Exit or fundraising considerations

### 6. Risk Analysis
Identify and rate (Low/Medium/High) the top 7 business risks:
| Risk | Category | Likelihood | Impact | Mitigation |
|------|----------|-----------|--------|------------|

Be specific with numbers. Use ₹ for Indian markets or $ where globally applicable.
"""
