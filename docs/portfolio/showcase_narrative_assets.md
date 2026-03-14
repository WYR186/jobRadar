# Showcase Narrative Assets

Updated: 2026-03-13

## 30-Second Version

JobRadar is a decision-support platform for international students applying to US tech jobs. Instead of just listing jobs, it helps users quickly judge sponsorship risk, prioritize where to apply, and choose the best resume variant. The system is built as a modular monolith with API, async worker, and contract-driven data models, with clear demo and runbook support for team handoff.

## 90-Second Version

JobRadar solves a practical problem in international-student job search: decision quality under visa constraints. Users import job postings by URL or text, the system structures key signals like sponsorship and role fit, and then supports downstream scoring and resume routing. The architecture separates API, worker, shared schemas, and data layer so it is maintainable and easy to iterate. In this branch, ingestion, resume management, and preferences are stable and demoable, while extraction/scoring/notification/feedback contracts are explicitly marked as stabilization areas. We also built smoke scripts, runbooks, and release checklists so the project is not just a prototype, but operationally understandable.

## 3-Minute Demo Version

JobRadar is built for international students who need to decide quickly which jobs are worth applying to.

First, we ingest jobs through URL or pasted JD text. This gives us normalized records and a reliable input baseline.

Second, we prepare the decision context: user preferences and available resume variants. This matters because application strategy is personal and visa-constrained.

Third, the architecture supports an enrichment loop: extraction for sponsorship and skill signals, scoring for priority and apply-worthiness, resume routing, then notification and feedback. In this branch, we can live-demo import/resume/preferences end-to-end, and we clearly show placeholder stages for still-stabilizing API contracts.

Fourth, we close with operational confidence: smoke scripts verify core paths, runbooks guide troubleshooting, and release checklists define go/no-go conditions. So reviewers can see both product value and engineering discipline.

## Product Highlights Script

- This is decision support, not an auto-apply bot.
- It focuses on the highest-cost decision points for international students.
- It treats sponsorship as a first-class signal, not a footnote.
- It links recommendation output to concrete action (which role, which resume, why now).
- It is designed to improve over time through feedback capture.

## Technical Highlights Script

- Modular-monolith architecture with clear API/worker/contract boundaries.
- Contract-first schemas to reduce cross-module ambiguity.
- Async-ready pipeline for extraction/scoring/notification workloads.
- Operational tooling: smoke scripts, triage playbooks, release gates, demo assets.
- Honest placeholder strategy to avoid demo drift and integration confusion.

## Recruiter-Friendly Short Intro

I built JobRadar to help international students make better application decisions under sponsorship constraints. It combines practical product thinking with strong engineering hygiene: clear architecture, explainable decision outputs, and robust demo/runbook assets that make the project easy to evaluate and hand off.
