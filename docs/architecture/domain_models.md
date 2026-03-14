# JobRadar — Domain Models

All domain models are defined as Pydantic v2 schemas in `core/schemas/`.
These are the **shared contracts** — frozen and versioned.

## CanonicalJob (`core/schemas/job.py`)

The normalized job record. All ingestion pipelines must produce this.

Key fields:
- `schema_version` — for migration tracking
- `source` / `source_url` / `source_job_id` — provenance
- `sponsorship_status` — `confirmed | likely | unknown | unlikely | denied`
- `job_type` — `intern | new_grad | full_time | unknown`
- `level` — `intern | entry | mid | senior | unknown`
- `tech_stack` / `domains` — structured tags

## ExtractionResult (`core/schemas/job.py`)

Output of the JD extraction pipeline. Contains:
- Sponsorship determination + confidence score + evidence
- Extracted skills, domains, level
- `extraction_method` — `rule_based | llm | hybrid`
- `raw_signals` — raw evidence dict for explainability

## ResumeFeatureSet (`core/schemas/resume.py`)

Extracted features from a resume. Used for resume routing and skill matching.
- `variant` — which resume version: `swe | ml | data | systems`
- Skills, languages, frameworks, domains
- Education metadata

## ScoreResult + ScoreBreakdown (`core/schemas/scoring.py`)

Final scoring output for a job.
- `total_score` — 0.0 to 1.0
- `breakdown` — per-dimension scores for explainability:
  - `sponsorship_score`
  - `skill_match_score`
  - `domain_match_score`
  - `level_match_score`
  - `recency_score`
- `recommended_resume_id` / `recommended_resume_variant` — resume routing
- `worth_applying` / `priority` — decision support

## NotificationPayload (`core/schemas/notification.py`)

What gets sent when a high-score job is found.
- `channel` — `console | slack | email`
- `key_reasons` — human-readable list of why this job is recommended
- `recommended_resume` — which variant to use

## UserPreferences (`core/schemas/user.py`)

User's job search configuration.
- `require_sponsorship` — always true for F1-OPT
- `visa_status` — `F1-OPT | H1B | GC | USC`
- `target_job_types` — intern, new_grad
- `min_score_threshold` / `notify_above_score` — filtering thresholds

## FeedbackEvent (`core/schemas/user.py`)

User actions on a job.
- `action` — `applied | skipped | saved | archived | flagged`
- Used for future learning / personalization

## Version Fields

All schemas include version fields:
- `schema_version` — Pydantic model version
- `extractor_version` — which extractor was used
- `scoring_version` — which scorer was used
- `feature_version` — which feature extractor was used
