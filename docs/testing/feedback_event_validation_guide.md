# Feedback Event Validation Guide

## Scope

This guide covers feedback event QA fixtures and validation behavior.

Primary fixture set:

- `fixtures/notification_cases/feedback_event_validation_cases.json`

## Event Types Covered

- `applied`
- `skipped`
- `bookmarked`
- `OA_received`
- `interview`
- `rejected`
- `offer`

Also includes invalid/duplicate-like cases.

## Validation Dimensions

- event type legality (shared vs QA-layer)
- metadata shape (`object` when present)
- timestamp format (ISO-8601)
- job association consistency (`job_id` non-empty)
- duplicate policy recommendation (`suppress`, `allow`, `terminal-event` style)

## Shared vs QA-layer Contract

- Shared `FeedbackEvent` currently supports: `applied|skipped|saved|archived|flagged`.
- QA-layer validator additionally supports stage/outcome events (`bookmarked`, `oa_received`, `interview`, `rejected`, `offer`) for forward compatibility.

## Regression-Sensitive Behavior

- Invalid job association must hard-fail.
- Replay-like duplicates should be marked for suppression.
- Extended lifecycle events should remain usable in QA assets even before shared schema freeze.
