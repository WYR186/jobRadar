# JobRadar — Scoring Engine (Phase 4)

## Overview

The scoring engine produces an explainable, multi-dimensional score for each job, classifies it into **Qualified / Stretch / Low Chance / Blocked**, routes the best resume, and generates a human-readable explanation.

## Score Dimensions

```
Overall Score = (Eligibility×0.40 + TechFit×0.35 + Relevance×0.25) × (1 - RiskPenalty)
```

### Eligibility (weight: 0.40)
Can this F1-OPT student even apply?

| Sub-dimension | Weight | Logic |
|---|---|---|
| `sponsor_fit` | 0.60 | YES→0.9+, UNCLEAR→0.45, NO→0.0 (hard block) |
| `level_fit` | 0.20 | Target job type match |
| `experience_fit` | 0.12 | Resume years vs JD requirement |
| `education_fit` | 0.08 | Resume edu level vs requirement |

### TechFit (weight: 0.35)
Does the resume match the JD technically?

| Sub-dimension | Weight | Logic |
|---|---|---|
| `required_skills_coverage` | 0.55 | % of required skills found in resume |
| `preferred_skills_overlap` | 0.20 | % of preferred skills found |
| `domain_alignment` | 0.25 | Resume domains ∩ job domains |

### ProjectRelevance (weight: 0.25)
Does the resume variant fit the job family?

| Sub-dimension | Weight | Logic |
|---|---|---|
| `job_family_match` | 0.50 | ML job → ML resume = 1.0, SWE resume = 0.7 |
| `domain_overlap` | 0.30 | Domain set overlap |
| `variant_alignment` | 0.20 | Direct variant-family match |

### Risk Penalty (modifier)
Reduces overall score for red flags.

| Risk Factor | Penalty | Trigger |
|---|---|---|
| Sponsor unclear | 0.08 | No explicit signal |
| Red flags | 0.15 | Clearance, citizenship, denial |
| Level mismatch | 0.20 | level_fit < 0.30 |
| Low quality post | 0.05 | No tech stack detected |
| Max penalty cap | 0.50 | Never penalize more than 50% |

## Classification Rules

```
if hard_blocked (sponsor denied, clearance, citizenship):
    → BLOCKED

if overall < 0.30:
    → LOW CHANCE

if sponsor UNCLEAR and overall < 0.45:
    → LOW CHANCE (too risky for F1-OPT)

if overall >= 0.60 AND eligibility >= 0.55 AND no red_flags:
    → QUALIFIED

else:
    → STRETCH
```

## Resume Routing

For each active resume:
```
route_score = tech_fit × 0.60 + project_relevance × 0.40
```

Best resume = highest route_score.
Explanation includes margin vs. second-best resume.

## Explanation Payload

```json
{
  "classification": "Qualified",
  "classification_reason": "Strong fit with confirmed sponsorship",
  "sponsor_verdict": "Will sponsor (confidence: 88%)",
  "top_reasons": ["Sponsorship confirmed", "Matches 4/5 required skills"],
  "missing_skills": ["Kubernetes"],
  "red_flags": [],
  "best_resume_variant": "ml",
  "best_resume_reason": "'ml' resume — matches required skills: PyTorch, TensorFlow",
  "caution_notes": []
}
```

## Known Limitations (v1)

| Limitation | Fix in Phase |
|---|---|
| No resume text parsing — uses uploaded features only | Phase 5 polish |
| No company history for `likely` sponsorship | Phase 6 |
| Tech stack detection is keyword-based | Phase 6 LLM |
| No recency score yet | Phase 6 |
| Single user only | Out of scope |

## Notification Handoff

After scoring, Phase 5 notification routing reads:
- `classification` — primary routing signal
- `overall_score` — threshold comparison vs `notify_above_score`
- `explanation` — powers digest content
- `best_resume_variant` — included in notification
- `worth_applying` — used as pre-filter
