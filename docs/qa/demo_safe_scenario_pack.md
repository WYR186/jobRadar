# Demo-safe Scenario Pack

Last updated: 2026-03-13
Source of truth: `fixtures/qa/demo_safe_scenario_pack.json`

## Recommended Live Demo Scenarios

1. Explicit no-sponsorship -> Low Chance
- Fixtures: `SPON-B001`, `SCR-R003`
- Why it is stable: explicit denial signals + deterministic red flags.

2. Sponsor unclear + strong fit -> Stretch
- Fixtures: `SPON-B005`, `SCR-R002`
- Why it is stable: uncertainty-aware recommendation without over-claim.

3. Resume routing close-call (SWE vs ML)
- Fixtures: `ROUTE-006`, `ROUTE-C001`
- Why it is stable: route ordering and selected reason are contract-checked.

4. Re-score dedup suppression
- Fixtures: `DEDUP-001`, `NOTIF-R006`
- Why it is stable: anti-duplicate behavior has explicit expected outcome.

5. Mixed Qualified/Stretch digest ordering
- Fixture: `DIG-001`
- Why it is stable: sorted output and reason snippets are regression-covered.

## Avoid in Live Demo

1. Legal-heavy sponsor language with no explicit policy
2. Aggregate/read API semantics (current bounded QA scope has no dedicated acceptance fixtures)
3. Extended feedback lifecycle as if it were shared-core frozen contract
