# Frontend Readiness Checklist

Updated: 2026-03-13

## API Adapter Compatibility
- [ ] Jobs list adapter matches `GET /jobs` response shape.
- [ ] Job detail adapter handles `has_extraction` and missing extraction payload gracefully.
- [ ] Resume adapter handles both `uploaded` and `duplicate` upload responses.
- [ ] Preferences adapter maps all currently supported PATCH fields.

## Empty/Partial States
- [ ] UI handles empty jobs list without crash.
- [ ] UI handles empty resumes list without crash.
- [ ] UI handles missing score/extraction endpoints with explicit UX fallback.
- [ ] UI handles missing notification digest with placeholder message.

## E2E Demo States
- [ ] Import result appears in list within expected refresh strategy.
- [ ] Job detail renders even when `has_extraction=false`.
- [ ] Decision UI can show score placeholder when score is unavailable.
- [ ] Best-resume area can show "pending score" state.
- [ ] Feedback UI state (if present) degrades gracefully when endpoint is absent.

## Data Contract Drift Guard
- [ ] Frontend uses contract file(s) or typed adapters, not hardcoded field assumptions.
- [ ] Any API contract change triggers adapter sanity pass before demo.
