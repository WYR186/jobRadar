# JobRadar Showcase Flow

## Demo Narrative Goal
Use one continuous path to show JobRadar as a sponsor-aware decision support product, not a generic job board.

Core story:
1. identify high-value opportunities
2. inspect one job deeply
3. understand recommendation and risk
4. see notification loop
5. record feedback action
6. review export/archive artifacts

## Recommended Live Demo Path

1. **`/` Dashboard (Decision Command Center)**
   - show `Action Needed Queue`
   - show `Sponsor-Sensitive Highlights`
   - mention `Qualified / Stretch / Low Chance` framing
2. **`/jobs` Decision Jobs List**
   - show ranked cards with class label, score, sponsor status, best resume
   - use filters briefly to prove triage usefulness
3. **`/jobs/[id]` Showcase Job Detail**
   - open the representative job from dashboard/jobs shortcut
   - explain sponsor evidence + score breakdown + red flags + recommendation
4. **`/jobs/[id]#resume-recommendation`**
   - explain why this resume is selected and alternatives
5. **`/notifications` Notification Loop**
   - show latest digest + recent alerts + mode card
6. **`/jobs/[id]#feedback-actions`**
   - submit one feedback action (applied/skip/interview) to close the loop
7. **`/archive` Export & Archive Review**
   - show export summary previews
   - show latest vs archived digest/decision snapshots
   - explain current personal-first boundaries and future-ready hints

## Why This Flow Works
- starts from high-level decision queue
- quickly drills into flagship detail page
- ends with actionability (notifications + feedback) plus reviewability (export/archive)
- avoids backend-implementation digressions

## Suggested Spoken Script (Short)
- “Dashboard tells me what needs attention now.”
- “Jobs list ranks opportunities by sponsor-aware decision signals.”
- “Detail page explains why to apply or skip and which resume to use.”
- “Notifications convert decisions into actionable alerts/digests.”
- “Feedback captures outcomes to complete the decision loop.”
- “Export/archive view makes the workflow reviewable without pretending to be full document management.”
