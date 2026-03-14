# JobRadar Demo Narrative

Updated: 2026-03-13
Audience: recruiter, reviewer, technical interviewer
Length: 8-12 minutes

## 1) Problem Background

When students apply to US tech roles, the bottleneck is not finding job links. The bottleneck is decision quality under uncertainty:
- Is sponsorship possible for this role?
- Does this role fit my profile now?
- Should I apply now, save for later, or skip?

JobRadar is designed as a decision-support system for this exact workflow.

## 2) Why International Students Need This Tool

International students operate under stricter constraints than general job seekers:
- Visa and sponsorship rules directly affect eligibility.
- Application time is limited, so poor prioritization is expensive.
- Resume strategy is not one-size-fits-all; variant choice matters by role.

JobRadar converts noisy posting text into structured signals, then maps those signals to practical actions.

## 3) Product Core Flow

1. Ingest a job posting (URL or text).
2. Extract sponsorship and role signals.
3. Score the role against preferences and resume options.
4. Recommend whether to apply and which resume variant to use.
5. Push high-signal roles through digest/notifications.
6. Record user feedback (applied/saved/skipped) to close the learning loop.

## 4) Storyline: One Role from Import to Decision

Use one concrete example during demo:

- Step A: Import a software intern posting with `POST /jobs/import/text`.
- Step B: Show job detail and extraction status (`has_extraction`).
- Step C: Explain score/class result target: `total_score`, `worth_applying`, `priority`.
- Step D: Show available resume variants and explain best-resume routing logic.
- Step E: Show digest output concept for high-score opportunities.
- Step F: Show feedback action payload (`applied` or `saved`) and explain loop closure.

## 5) How the Closed Loop Connects

### Sponsor filtering
Turns ambiguous JD text into explicit sponsorship signals.

### Scoring
Combines sponsorship fit + skill/domain fit + recency into a decision-oriented score.

### Best resume
Routes to the best candidate resume variant for that role.

### Notification/digest
Surfaces top opportunities quickly, based on threshold and priorities.

### Feedback
Captures user outcomes to continuously refine future decisions.

## 6) Current Boundaries and Future Direction

### What is stable now in this branch
- Job import APIs
- Job list/detail APIs
- Resume upload/list APIs
- Preferences get/patch APIs

### What is being stabilized
- Extraction result REST endpoints
- Score/class label REST endpoints
- Notification/digest REST endpoints
- Feedback write/read REST endpoints

### How to present this honestly in demo
- Show live steps directly with API calls.
- Use placeholder snapshots for pending APIs.
- State clearly which parts are scaffolded and which are production-ready.

## Suggested Closing Statement

"JobRadar is not trying to automate applications. It is designed to improve decision quality for international students: where to spend effort, why, and with which resume, while keeping the system explainable and operationally testable." 
