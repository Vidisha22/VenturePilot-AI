"""
agents/funding_advisor_agent.py
────────────────────────────────
Agent 5 – Funding Advisor

Generates:
  • Funding Strategy & Rounds
  • Startup India / MSME Schemes
  • Government Grants & Incentives
  • Investor Targeting Strategy
  • Legal Structure Guidance
"""

from __future__ import annotations

from typing import Any, Dict
from agents.base_agent import BaseAgent


class FundingAdvisorAgent(BaseAgent):

    name = "Funding Advisor Agent"
    description = "Advises on funding strategy, Startup India/MSME schemes, and legal structure."

    def _rag_query(self, inputs: Dict[str, Any]) -> str:
        return (
            f"startup India MSME funding government schemes grants "
            f"angel investor seed funding {inputs.get('location', 'India')}"
        )

    def _build_prompt(self, inputs: Dict[str, Any]) -> str:
        context = self._format_context(inputs)
        return f"""You are a startup funding expert and legal advisor with deep knowledge of Indian startup ecosystem, government schemes, and global VC landscape.

## Startup Context
{context}

## Your Task
Produce a comprehensive **Funding & Legal Advisory Report** with the following sections:

### 1. Funding Strategy Overview
- Recommended funding path based on budget (₹{inputs.get('budget', 'available')})
- Bootstrap vs. external funding recommendation with justification
- Ideal funding timeline aligned with growth stages

### 2. Funding Rounds Roadmap
| Round | Stage | Amount | Dilution | Timing | Use of Funds |
|-------|-------|--------|----------|--------|--------------|
| Pre-seed | | | | | |
| Seed | | | | | |
| Series A | | | | | |

### 3. Startup India Schemes & Benefits
List all applicable schemes with details:
- **DPIIT Recognition**: Eligibility, benefits, application process
- **Fund of Funds (FFS)**: How to access SIDBI-backed funds
- **Credit Guarantee Scheme (CGTMSE)**: For loan collateral waiver
- **Seed Fund Scheme (SISFS)**: ₹20 lakh to ₹50 lakh grants
- **Income Tax Exemption (Section 80-IAC)**: 3-year tax holiday
- **IPR Protection Scheme**: Subsidised patent filing

### 4. MSME Schemes & Benefits
- **Udyam Registration**: Steps and benefits
- **MUDRA Loan (Shishu / Kishore / Tarun)**: Eligibility and limits
- **CGTMSE Scheme**: Collateral-free loans up to ₹2 crore
- **Technology Upgradation Fund**: Capital subsidy details
- **ZED Certification**: Quality and export benefits

### 5. Other Government Grants
- Atal Innovation Mission (AIM) grants
- BIRAC / DST grants for deep tech
- State-level incubator programs for {inputs.get('location', 'the target state')}
- NASSCOM / FICCI startup programs

### 6. Investor Targeting Strategy
- Type of investors to target (Angel / VC / Family Office / Strategic)
- Top 10 relevant Indian VCs/angels for this sector
- How to approach investors: warm intro vs. cold outreach
- Pitch timeline: pre-pitch, pitch, follow-up

### 7. Legal Structure & Compliance
**Recommended Legal Structure**: Private Limited / LLP / OPC (with justification)
- **Incorporation Steps**: Step-by-step via MCA portal
- **Essential Registrations**: GST, PAN, TAN, MSME, DPIIT
- **IP Protection**: Trademark, patent, copyright checklist
- **Compliance Calendar**: Monthly, quarterly, annual obligations
- **Labour Law Basics**: PF, ESI, gratuity thresholds

### 8. Legal Risks & Due Diligence Checklist
List the top 5 legal risks for this startup and how to mitigate them.

Be specific. Provide actual scheme names, amounts, and URLs where known.
"""
