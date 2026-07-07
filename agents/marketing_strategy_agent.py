"""
agents/marketing_strategy_agent.py
────────────────────────────────────
Agent 6 – Marketing Strategy

Generates:
  • Go-to-Market Strategy
  • Digital Marketing Plan
  • Content & Social Media Strategy
  • Brand Identity Guidelines
  • Customer Acquisition Channels
"""

from __future__ import annotations

from typing import Any, Dict
from agents.base_agent import BaseAgent


class MarketingStrategyAgent(BaseAgent):

    name = "Marketing Strategy Agent"
    description = "Creates a full go-to-market and digital marketing strategy."

    def _rag_query(self, inputs: Dict[str, Any]) -> str:
        return (
            f"go to market strategy digital marketing content marketing "
            f"customer acquisition {inputs.get('industry', '')} startup"
        )

    def _build_prompt(self, inputs: Dict[str, Any]) -> str:
        context = self._format_context(inputs)
        return f"""You are a growth marketing expert and CMO-level advisor who has scaled multiple startups from 0 to 1 million users.

## Startup Context
{context}

## Your Task
Produce a detailed **Marketing Strategy Report** with the following sections:

### 1. Go-to-Market (GTM) Strategy
- Primary GTM motion (Product-led / Sales-led / Community-led)
- Initial target customer segment (beachhead market)
- 90-day launch plan:
  Week 1–4: Pre-launch activities
  Week 5–8: Launch activities
  Week 9–12: Post-launch optimisation

### 2. Brand Identity Guidelines
- Brand personality (3–5 adjectives)
- Tone of voice
- Suggested brand name characteristics
- Visual identity recommendations (colour palette mood, typography style)
- Brand messaging hierarchy (tagline → value prop → proof points)

### 3. Digital Marketing Channels (Prioritised)
For each recommended channel, provide:
| Channel | Priority | Monthly Budget | Expected CAC | KPIs |
|---------|----------|---------------|--------------|------|
| SEO/Content | | | | |
| Google Ads | | | | |
| Social Media (specify) | | | | |
| Email Marketing | | | | |
| Influencer/Partnerships | | | | |
| Community Building | | | | |

### 4. Content Marketing Plan
- Blog/SEO strategy: 5 high-value content topics
- Video content: YouTube / Reels strategy
- Thought leadership: LinkedIn / Twitter playbook
- Content calendar framework (Weekly cadence)

### 5. Social Media Strategy
Platforms to focus on (based on target audience {inputs.get('target_audience', '')}):
- Platform 1: Content mix, posting frequency, engagement tactics
- Platform 2: Content mix, posting frequency, engagement tactics
- Platform 3: Content mix, posting frequency, engagement tactics

### 6. Customer Acquisition Strategy
- Organic acquisition channels (SEO, referrals, community)
- Paid acquisition channels (PPC, social ads)
- Partnership & B2B channels if applicable
- Referral / viral loop design
- Target CAC: ₹_____ and how to achieve it

### 7. Retention & Engagement Strategy
- Onboarding experience design
- Email nurture sequence (7-step)
- Loyalty / rewards program
- NPS measurement plan

### 8. Marketing Budget Allocation
Suggest allocation of ₹{inputs.get('budget', 'available budget')} for marketing:
| Category | % Allocation | Amount | Rationale |
|----------|-------------|--------|-----------|

### 9. Key Marketing Metrics (OKRs)
- Monthly Active Users (MAU) target
- CAC, LTV, Churn Rate targets
- Content metrics (traffic, leads, conversion)
- 30 / 60 / 90-day marketing milestones

Be specific, data-driven, and tailored to the Indian market context.
"""
