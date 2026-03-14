# JobRadar Demo/Seed Assets

This folder contains reusable local demo payloads and workflow examples.

## Contents
- `jobs/`: request bodies for `POST /jobs/import/url` and `POST /jobs/import/text`.
- `preferences/`: request bodies for `PATCH /preferences`.
- `resumes/`: sample response-shaped resume metadata for demo docs.
- `feedback/`: feedback action payload templates for e2e demo.
- `notifications/`: digest/notification expected-output templates.
- `files/`: local file assets used by upload examples/smoke scripts.
- `workflows/`: extraction/scoring/e2e trigger sequence examples with placeholder notes.
- `assumptions.md`: stability and placeholder assumptions.

## Usage
- REST Client: use files from `examples/api/jobradar.http`.
- Baseline smoke: run `scripts/smoke/full_smoke.sh`.
- E2E smoke: run `scripts/smoke/e2e_demo_smoke.sh`.
