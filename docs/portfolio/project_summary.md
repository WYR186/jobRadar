# JobRadar Project Summary

Updated: 2026-03-13

## One-Sentence Summary
JobRadar is an AI-assisted decision-support platform that helps international students prioritize US tech job applications using sponsorship-aware job intelligence, score-based ranking, and resume routing.

## What Problem It Solves
Most job tools optimize search breadth, but international students need decision quality:
- sponsorship ambiguity creates hidden risk,
- manual JD screening does not scale,
- choosing the right resume variant is inconsistent,
- high-signal roles are easy to miss without a structured loop.

## Solution Shape
JobRadar combines:
1. Input ingestion (URL/text)
2. Structured JD intelligence (sponsorship/skills/domain signals)
3. Decision scoring and prioritization
4. Best-resume recommendation
5. Notification/digest surfacing
6. Feedback loop for future ranking quality

## Why It Is Portfolio-Worthy
- Domain depth: built for a real high-stakes niche (international student recruiting).
- System thinking: clear separation between API, async processing, contracts, and data.
- Explainability focus: decisions are intended to include transparent reasons and breakdowns.
- Operational readiness: includes smoke scripts, runbooks, triage playbooks, and demo flows.

## Current Branch Scope (Honest Status)
### Stable now
- Job import and listing APIs
- Resume upload/listing APIs
- Preferences APIs
- Local smoke and integration runbooks

### In stabilization
- Extraction/scoring/notification/feedback public API contracts

## Suggested Portfolio Positioning
"I built JobRadar as a domain-specific decision-support system, not a generic AI wrapper. The key design goal is to turn noisy job postings into actionable and explainable application decisions for international students."
