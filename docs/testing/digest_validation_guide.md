# Digest Validation Guide

## Scope

This guide defines digest QA assets for sorting, truncation, dedup suppression, and summary integrity.

Primary fixture sets:

- `fixtures/notification_cases/digest_regression_cases.json`
- `fixtures/notification_cases/digest_payload_contract_cases.json`

## Coverage Expectations

- Mixed Qualified/Stretch ordering by descending score
- Truncation behavior with `max_items`
- Sponsor risk visibility in digest entries
- Best resume field visibility
- Top reasons summary quality
- Duplicate item suppression
- Empty digest handling

## Contract Shape (QA-layer)

Required digest payload fields:

- `digest_date` (`YYYY-MM-DD`)
- `channel` (`console|slack|email`)
- `items` (list)

Required digest item fields:

- `job_id`
- `title`
- `company`
- `total_score`
- `sponsorship_status`
- `key_reasons`

## False Positive / False Negative Risks

- False positive: duplicate job appears multiple times in same digest.
- False negative: valid high-signal jobs dropped by unstable sorting/truncation.

## Contract Freeze Note

Digest payload is currently validated in QA layer; shared `core/schemas` digest contract is not frozen yet.
