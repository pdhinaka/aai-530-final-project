# Organization Profile: Cascadia Clinical Decisions (fictional)

*Cascadia Clinical Decisions is a fictional company created for the MS-AAI 530 Team 7 project. Competitor names are real, public market participants; nothing here reflects any real company's internal strategy.*

## Who we are

Cascadia Clinical Decisions is a mid-sized healthcare software company (~400 employees) that sells clinical decision support (CDS) and utilization management (UM) software to health plans and public-sector behavioral health organizations.

## Products

| Product | What it does | Primary buyers |
|---|---|---|
| **Cascadia Criteria** | Evidence-based medical necessity criteria for inpatient, post-acute, and outpatient services | Health plans, hospital UM departments |
| **Cascadia Auth** | Prior authorization workflow and decision automation, including FHIR-based electronic prior authorization | Health plans, provider organizations |
| **Cascadia BH** | Behavioral health level-of-care criteria, SMHS/DMC-ODS medical necessity documentation, and access/timeliness reporting | Medi-Cal managed care plans, California county Mental Health Plans and DMC-ODS counties |
| **Cascadia Insights** | Analytics on authorization volumes, turnaround times, denial/overturn rates, and quality measures (HEDIS, MCAS, BHAS) | All customers |

## Customers

- **Core (≈70% of revenue):** Commercial and Medicare Advantage health plans nationally.
- **Growth segment (≈20%, fastest growing):** California Medi-Cal managed care plans and county behavioral health departments.
- **Other (≈10%):** Hospitals and integrated delivery systems.

## Strategic priorities (next 24 months)

1. **Prior authorization compliance.** Help customers meet federal prior authorization timelines and electronic prior authorization API requirements.
2. **Responsible AI in UM.** Expand AI-assisted review while ensuring licensed clinicians make adverse determinations and AI use is transparent and auditable.
3. **California behavioral health.** Win county and plan contracts as California integrates SMHS and SUD administration and expands behavioral health services.
4. **Quality measurement.** Keep Cascadia Insights current with changes to HEDIS, MCAS, and BHAS measure specifications.
5. **Interoperability.** Stay aligned with FHIR, USCDI, and ONC/ASTP certification requirements.

## Main competitors and adjacent vendors

- **Criteria and UM:** InterQual (Optum), MCG Health, eviCore (Evernorth), Carelon (Elevance Health)
- **AI-driven prior authorization:** Cohere Health, Availity
- **Behavioral health software:** Netsmart, Qualifacts

## What counts as a strategic signal for us

A development is a **strategic signal** if it plausibly changes what our customers must do, what they will buy, how competitors position themselves, or how our products must work. Typical examples:

- A new or revised regulation, guidance notice, or contract requirement affecting UM, prior authorization, medical necessity, behavioral health services, or quality reporting
- A payer changing its prior authorization, AI, or UM practices
- A competitor launching a product, acquiring a company, or forming a partnership in CDS/UM
- A technology or AI policy change affecting clinical decision support
- A clinical or market trend that shifts demand for UM or behavioral health services

## Relevance scale (used by both the LLM and human labelers)

| Level | Definition |
|---|---|
| **High** | Directly affects a Cascadia product, a core customer obligation, or a named competitor; likely requires action or a product/roadmap decision within 12 months. |
| **Medium** | Affects our market or customers indirectly, or is an early-stage development (proposed rule, pilot, announcement without details) worth monitoring. |
| **Low** | Healthcare news that is interesting but has no clear connection to our products, customers, or competitors. |

## Signal categories

Assign exactly one **primary** category. When a document could fit several, use the tie-break rule.

| Category | Who acted | Examples |
|---|---|---|
| **Regulatory / policy** | A government body or a government-commissioned reviewer | CMS or DHCS rules and notices, ONC/ASTP or FDA guidance, state laws, DMHC or OIG actions, DHCS External Quality Review reports, MedPAC reports |
| **Payer / UM** | A health plan, payer, or payer trade group | Prior authorization changes, UM or AI-review policies, coverage or medical necessity changes |
| **Market / technology** | Anyone else | Competitor or vendor launches, acquisitions, and partnerships; AI and health IT developments; industry and utilization trends |

**Tie-break rule:** classify by *who acted*. A government body acting means Regulatory/policy, even if the topic is AI. A payer acting means Payer/UM. Everything else is Market/technology.
