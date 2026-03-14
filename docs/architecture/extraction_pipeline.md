# JobRadar — Extraction Pipeline (Phase 3)

## Overview

The JD Intelligence pipeline converts raw job description text into structured, explainable intelligence. It is the core analytical layer of JobRadar and the primary driver of sponsor filtering.

```
raw_text
    │
    ▼
┌─────────────────────────────┐
│  1. Pre-processing           │  Clean whitespace, normalize encoding
└─────────────────────────────┘
    │
    ▼
┌─────────────────────────────┐
│  2. Section Splitting        │  responsibilities / requirements / work_auth / etc.
└─────────────────────────────┘
    │
    ▼
┌───────────────────────────────────────────────────────────┐
│  3. Deterministic Extractors (run in parallel)             │
│     ├── SponsorExtractor  → deny/confirm/clearance signals │
│     ├── SkillsExtractor   → required/preferred/tech_stack  │
│     ├── ExperienceExtractor → years / education            │
│     └── RemoteExtractor   → remote/hybrid/onsite           │
└───────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────┐
│  4. Sponsor Detection        │  Aggregate signals → decision + confidence
└─────────────────────────────┘
    │
    ▼
┌─────────────────────────────┐
│  5. Result Assembly          │  Build ExtractionResult
└─────────────────────────────┘
    │
    ▼
┌─────────────────────────────┐
│  6. Persistence              │  Save to job_extractions, update Job
└─────────────────────────────┘
    │
    ▼  [Phase 4 — not yet]
┌─────────────────────────────┐
│  7. LLM Enhancement          │  Summary, nuanced signals
└─────────────────────────────┘
```

## Section Splitter

**File:** `core/services/jd_section_splitter.py`

Splits raw JD text into labeled sections using regex pattern matching on common section headers.

Known sections:
| Section | Patterns | Priority |
|---|---|---|
| `work_auth` | "work authorization", "visa sponsorship", "immigration" | Highest — sponsor-critical |
| `responsibilities` | "what you'll do", "your role", "responsibilities" | High |
| `requirements` | "requirements", "basic qualifications", "must have" | High |
| `preferred` | "preferred", "nice to have", "bonus points" | Medium |
| `education` | "education requirements", "degree requirements" | Medium |
| `benefits` | "benefits", "what we offer", "perks" | Low |
| `company` | "about us", "who we are" | Low |
| `misc` | everything else | Default |

**Strategy:** Header line detection → position-based splitting → small chunk merging.

## Sponsor Detection

**Files:** `core/services/extractors/sponsor.py`, `core/services/sponsor_detection.py`

### Signal Taxonomy

| Signal Type | Examples | Restrictive for F1-OPT? |
|---|---|---|
| `sponsor_deny` | "will not sponsor", "no H1B", "no OPT" | Yes |
| `clearance` | "TS/SCI required", "ITAR", "security clearance" | Yes (citizenship implied) |
| `citizenship` | "must be US citizen", "citizens only" | Yes |
| `no_cpt_opt` | "no CPT", "no OPT" | Yes |
| `sponsor_confirm` | "will sponsor H1B", "sponsorship available" | No (positive) |
| `work_auth` | "must be authorized to work" | Ambiguous (legal boilerplate) |
| `equal_opportunity` | "EEO employer" | No (neutral) |

### Decision Logic

```
if clearance_signals:
    decision = NO  (clearance requires citizenship)
elif citizenship_signals:
    decision = NO
elif deny_signals:
    decision = NO
elif confirm_signals:
    decision = YES
else:
    decision = UNCLEAR
```

### Confidence Calibration

- Single signal: use pattern confidence directly (0.70–0.97)
- Multiple signals for same decision: `min(max_conf + 0.04 * (n-1), 0.99)`
- No signals: 0.50

### SponsorDecision → SponsorshipStatus mapping

| SponsorDecision | SponsorshipStatus (legacy) |
|---|---|
| YES | confirmed |
| NO | denied |
| UNCLEAR | unknown |

## Evidence Format

All evidence is stored as `EvidenceSpan` objects:

```json
{
  "text": "...context window around matched phrase...",
  "section": "work_auth",
  "signal_type": "sponsor_deny",
  "confidence": 0.95,
  "start_char": 1240,
  "end_char": 1291
}
```

Evidence spans are stored in `job_extractions.evidence_spans` as JSON.

## Red Flags (for international students)

Automatically generated when restrictive signals are found:

- `"Security clearance required — not available to F1-OPT students"`
- `"US citizenship required"`
- `"Explicit sponsorship denial in JD"`
- `"No CPT/OPT explicitly stated"`

## Current Limitations

| Limitation | Impact | Fix in Phase |
|---|---|---|
| Rule-based only | Misses nuanced language, sarcasm, negations | Phase 4 (LLM) |
| No context window | "Does not require sponsorship" may be missed | Phase 4 |
| No negation handling | "We do not say we won't sponsor" mismatch | Phase 4 |
| Summary field is null | No JD summary | Phase 4 |
| No company history lookup | `likely` sponsorship never assigned | Phase 5 |

## Scoring Handoff (Phase 3 next step)

After extraction, the scoring pipeline will:
1. Read `sponsorship_status` → apply sponsor weight (highest weight component)
2. Read `required_skills` → compare against resume features
3. Read `domains` → compare against user target domains
4. Read `level` → compare against target job types
5. Produce `ScoreResult` with breakdown

Key contract: `ExtractionResult.sponsorship_status` and `ExtractionResult.required_skills` are the primary scoring inputs.

## Versioning

| Field | Current | Bumps when |
|---|---|---|
| `schema_version` | 2.0 | ExtractionResult shape changes |
| `extractor_version` | 0.3 | Extractor rules change |
| `pipeline_version` | 3.0 | Pipeline stages change |
| `prompt_version` | null | Phase 4: LLM prompt changes |
