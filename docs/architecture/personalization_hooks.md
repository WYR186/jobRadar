# Personalization Hooks

## Overview

The personalization hook system provides a clean interface between the
scoring/notification pipeline and future ML-based personalization.

All hooks live in `core/services/personalization_hooks.py` and are designed
as **stateless service methods** that accept a database session plus optional
user preferences.

The current implementation is intentionally minimal — **no ML is involved**.
Every hook either returns a default value or performs a simple DB lookup.
The architecture ensures that replacing these with ML predictions requires
no changes to the calling code.

---

## ScoreCalibration

### What it does
Returns additive boosts to raw dimension scores before the overall score
is computed.

### Output

```python
class ScoreCalibration:
    eligibility_boost: float   # default 0.0
    tech_fit_boost: float      # default 0.0
    relevance_boost: float     # default 0.0
```

### Current implementation
**No-op.** All boosts return 0.0 regardless of input.

### Intended usage in scoring_service.py

```python
hooks = PersonalizationHooks()
calibration = hooks.get_score_calibration(db, user_prefs)
eligibility = compute_eligibility(...) + calibration.eligibility_boost
```

### Future ML hook
Train a regression model on `(job_family, company_size, user_domain_history) → delta_score`.
Replace constant returns with model predictions. No interface changes needed.

---

## CompanyMemory

### What it does
Looks up what we know about a company from the user's feedback history.
Useful for adjusting confidence in sponsor status and avoiding re-applying
to companies where the user was previously rejected.

### Output

```python
class CompanyMemory:
    known_sponsor: bool | None   # None = no data
    past_applied: bool
    past_outcome: str | None     # offer | rejected | withdrawn | ...
```

### Current implementation
Queries `feedback_events` via a `job_id IN (SELECT id FROM jobs WHERE company_name = ?)` subquery.

- `known_sponsor=True` if any event at this company has `action='offer'`
- `known_sponsor=False` if any event has `classification_snapshot='Blocked'`
- `known_sponsor=None` if no relevant events exist
- `past_applied=True` if any application-stage action exists
- `past_outcome` = the `action` of the most recent event

### Data freshness
Results reflect the current state of `feedback_events`. No caching is applied.

### Future ML hook
Use outcome data to train a sponsor probability model per company.
Adjust `sponsorship_confidence` dynamically based on historical outcomes.

---

## EffectiveThresholds

### What it does
Returns the notification and digest thresholds to use for the current user,
reading from `user_preferences` if set, otherwise returning hardcoded defaults.

### Output

```python
class EffectiveThresholds:
    realtime_min_score: float   # default 0.75
    digest_min_score: float     # default 0.50
    stretch_notify_min: float   # default 0.50
```

### Defaults

| Threshold            | Default | Purpose                                      |
|----------------------|---------|----------------------------------------------|
| `realtime_min_score` | 0.75    | Minimum score to trigger a realtime alert    |
| `digest_min_score`   | 0.50    | Minimum score to include in daily digest     |
| `stretch_notify_min` | 0.50    | Minimum score for a Stretch classification   |

### Current implementation
Reads `user_prefs.notify_above_score` for `realtime_min_score`.
`digest_min_score` and `stretch_notify_min` fall back to hardcoded defaults
(no corresponding user_prefs columns exist yet).

### UserPreferences integration
When `user_prefs` is `None` (user has not set preferences), all three
thresholds use defaults. When `user_prefs` is provided, `notify_above_score`
overrides `realtime_min_score`.

### Future extension
Add `digest_min_score` and `stretch_notify_min` columns to `user_preferences`
table and plumb them through here.

---

## Hook Usage Pattern

Hooks are intended to be called at the top of `ScoringService.score_job`
and `NotificationService.notify_job`:

```python
from core.services.personalization_hooks import PersonalizationHooks

hooks = PersonalizationHooks()
calibration = hooks.get_score_calibration(db, prefs)
memory = hooks.get_company_memory(db, job.company_name)
thresholds = hooks.get_effective_thresholds(db, prefs)
```

No initialization parameters are needed — `PersonalizationHooks` is stateless.

---

## Implemented vs Placeholder

| Hook                     | Status       | Notes                                      |
|--------------------------|--------------|--------------------------------------------|
| `get_score_calibration`  | Placeholder  | Returns 0.0 boosts; no ML                 |
| `get_company_memory`     | Implemented  | Queries feedback_events; simple logic      |
| `get_effective_thresholds` | Implemented | Reads user_prefs.notify_above_score        |

---

## Adding a New Hook

1. Add a new output schema (Pydantic `BaseModel` with `ConfigDict(from_attributes=True)`)
2. Add a method to `PersonalizationHooks` with signature `(self, db: Session, ...) -> NewSchema`
3. Return a sensible default / no-op value
4. Document the ML integration point in a comment

This ensures the calling code never needs to handle `None` returns from hooks.
