# Screenshot Guide (Portfolio / README / Demo Slides)

## Goal
Capture product value quickly with minimal explanation.

## Recommended Screenshot Set

1. **Decision Command Center (Dashboard)**
   - URL: `/`
   - Capture:
     - KPI row (Qualified / Stretch / Sponsor-sensitive / Action Needed)
     - Action Needed Queue
     - Sponsor-Sensitive Highlights
   - Message:
     - “This product prioritizes decisions, not just listings.”

2. **Decision Jobs List**
   - URL: `/jobs`
   - Capture:
     - decision cards with class label + sponsor status + best resume
     - filters area
   - Message:
     - “Users can triage opportunities by decision signal and risk.”

3. **Flagship Job Detail (Top + Mid)**
   - URL: `/jobs/[id]`
   - Capture:
     - Hero + Apply Recommendation Snapshot
     - Sponsor Evidence + Score Breakdown + Resume Recommendation
   - Message:
     - “One page answers whether to apply, why, and with which resume.”

4. **Job Detail (Action + Context)**
   - URL: `/jobs/[id]#feedback-actions`
   - Capture:
     - Feedback actions panel
     - Notification context panel
   - Message:
     - “Decision outcomes are captured and linked to notification loop.”

5. **Notifications & Digest Center**
   - URL: `/notifications`
   - Capture:
     - latest digest + recent alerts
   - Message:
     - “Decision outputs become actionable alerts and digest summaries.”

## Capture Tips
- prefer desktop width for hierarchy clarity
- keep data-source banner visible to show honesty (real vs fallback)
- avoid sections dominated by raw metadata when taking primary screenshots
- include at least one panel with explicit sponsor/risk signal

## If Key Fields Are Empty (What To Say)
- `class label / score / best resume` empty:
  - “This state is intentionally marked as provisional until scoring payload is available.”
- `sponsor evidence` empty:
  - “Sponsor verdict is available, evidence spans are still partial from extraction payload.”
- `digest/alerts` empty:
  - “Notification channels are integrated; this dataset currently has no eligible events.”
- `resume alternatives` empty:
  - “Route alternatives appear when backend exposes route score details for this job.”
