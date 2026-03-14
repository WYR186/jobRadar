# Dedup Boundary Guide

## Scope

This guide defines boundary QA assets for notification dedup behavior.

Primary fixture sets:

- `fixtures/notification_cases/dedup_boundary_cases.json`
- `fixtures/notification_cases/dedup_metadata_contract_cases.json`

## Boundary Cases Covered

- same job, same mode repeated
- same job realtime then digest
- same job reextract/rescore
- same job content changed while canonical identity stays same
- cooldown window active / expired

## Required Dedup Snapshot Fields

- `job_id`
- `canonical_identity`
- `dedup_key`
- `mode`
- `previous_notifications`

Optional cooldown fields:

- `cooldown_seconds`
- `elapsed_seconds`

## Regression-Sensitive Behavior

- Prevent spam from repeated same-mode notifications.
- Allow controlled sends when mode changes or material score changes.
- Avoid resend triggered only by non-material content edits.
- Enforce cooldown policy consistently.

## Notes

Dedup behavior here is validated as QA policy contracts; this does not replace backend dedup implementation logic.
