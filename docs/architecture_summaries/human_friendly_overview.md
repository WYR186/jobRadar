# JobRadar Architecture Summary (For Humans)

Updated: 2026-03-13

This document explains what each major part of JobRadar is for, without requiring source-level reading.

## 1) Input Layer

Purpose: turn messy job inputs into normalized records.

What enters the system:
- Job URL imports
- Pasted JD text
- User resume files
- User preference settings

Why it matters:
- A clean input layer makes every downstream step (extraction, scoring, notification) more reliable.
- Dedup and normalization reduce repeated work and noisy data.

## 2) JD Intelligence Layer

Purpose: convert raw job text into structured signals.

Signals this layer is designed to produce:
- Sponsorship status and confidence
- Skill/domain tags
- Level and job-type hints
- Evidence that explains why the signal was inferred

Why it matters:
- International-student decisions depend on sponsorship clarity.
- Structured signals enable consistent scoring rather than ad-hoc reading.

## 3) Scoring and Decision Layer

Purpose: rank opportunities by practical usefulness, not by text match only.

Decision outputs are designed to include:
- Total score
- Explainable score breakdown
- Apply-worthiness indicator
- Priority label
- Recommended resume variant

Why it matters:
- The user needs an action decision, not just metadata.
- Explainability increases trust in the recommendation.

## 4) Notifications and Feedback Layer

Purpose: close the loop between system suggestions and user behavior.

Notification side:
- Surfaces high-signal jobs through digest/channel delivery.

Feedback side:
- Captures actions such as applied/saved/skipped.

Why it matters:
- Without this loop, the system stays static.
- With feedback, ranking quality can improve over time.

## 5) Frontend / Dashboard Layer

Purpose: present decisions clearly and quickly.

Expected user views:
- Job list and detail
- Score and reasoning
- Recommended resume
- Preferences and thresholds
- Notification history and action logging

Why it matters:
- Decision support only works if outputs are understandable and fast to act on.

## 6) Why This Architecture

JobRadar uses a modular-monolith approach:
- Fast local development
- Clear boundaries by responsibility
- Easier contract management
- Lower early-stage operational complexity than microservices

In short:
- API handles input/output contracts.
- Worker handles asynchronous enrichment.
- Shared schemas keep data contracts consistent.
- DB stores the evolving decision history.

## Reality Check (Current Branch)

As of 2026-03-13, public APIs for import/resume/preferences are stable in this branch. Extraction/scoring/notification/feedback are represented in architecture and schema design, while parts of their API surface are still being stabilized.
