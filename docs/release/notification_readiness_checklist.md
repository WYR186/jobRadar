# Notification Readiness Checklist

Updated: 2026-03-13

## Trigger Preconditions
- [ ] Score threshold policy is set (`notify_above_score` or equivalent).
- [ ] Eligible jobs can be identified deterministically.
- [ ] Dedup rules for repeated notifications are defined.

## Delivery Channels
- [ ] `console` channel behavior is verifiable locally.
- [ ] `slack` channel configuration documented (if enabled).
- [ ] `email` channel configuration documented (if enabled).

## Digest Content
- [ ] Digest item contains job title/company/score/recommended resume.
- [ ] Digest item includes explainable key reasons.
- [ ] Digest timestamp/date semantics are consistent.

## Observability
- [ ] Notification send attempts are logged with job_id and channel.
- [ ] Failure events are logged with actionable error hints.
- [ ] Notification history can be queried (API or DB).

## Demo Safety
- [ ] Demo script can show at least one notification record or explicit placeholder.
- [ ] If no real digest endpoint, demo uses `examples/seed/notifications/digest_expected_example.json`.
