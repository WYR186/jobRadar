import type { InsightsOverviewApiContract, JobHistoryApiContract } from "@/lib/types/contracts";

const NOW = "2026-03-13T12:00:00Z";

export const mockInsightsOverviewContract: InsightsOverviewApiContract = {
  generated_at: NOW,
  recent_imports: 18,
  recent_extractions: 14,
  recent_scorings: 11,
  recent_alerts_count: 3,
  recent_digest_count: 2,
  sponsor_sensitive_count: 2,
  class_distribution: {
    qualified: 1,
    stretch: 2,
    low_chance: 1,
    unknown: 0
  },
  material_changes: {
    label_changed: 2,
    best_resume_changed: 1,
    sponsor_status_changed: 1
  },
  funnel: {
    tracked: 4,
    decision_ready: 3,
    applied: 1,
    interview: 1,
    offer: 0
  },
  feedback_summary: {
    window: "last_14_days",
    totals: {
      applied: 1,
      skipped: 1,
      oa_received: 1,
      interview: 0,
      rejected: 0,
      offer: 0
    },
    recent: [
      {
        event_id: "fb-1001-1",
        job_id: "job-1001",
        action: "oa_received",
        notes: "OA received within 24h after application.",
        created_at: "2026-03-13T10:20:00Z"
      },
      {
        event_id: "fb-1001-0",
        job_id: "job-1001",
        action: "applied",
        notes: "Applied with SWE resume.",
        created_at: "2026-03-12T21:15:00Z"
      },
      {
        event_id: "fb-1002-0",
        job_id: "job-1002",
        action: "skipped",
        notes: "Skipped until sponsorship is clarified.",
        created_at: "2026-03-12T22:30:00Z"
      }
    ]
  },
  activity: [
    {
      event_id: "act-1004-score-refresh",
      type: "scoring",
      job_id: "job-1004",
      title: "Score refreshed for Data Engineer Intern",
      summary: "Score moved to 74 with data resume still leading.",
      created_at: "2026-03-13T11:20:00Z"
    },
    {
      event_id: "act-1002-label-change",
      type: "decision_change",
      job_id: "job-1002",
      title: "Label changed for ML Engineer, New Grad",
      summary: "Classification moved from Low Chance to Stretch after skills alignment update.",
      created_at: "2026-03-13T10:45:00Z"
    },
    {
      event_id: "act-notification-9001",
      type: "notification",
      job_id: "job-1001",
      title: "Real-time alert sent",
      summary: "Console alert dispatched for qualified backend intern role.",
      created_at: "2026-03-13T08:10:00Z"
    },
    {
      event_id: "act-import-0313",
      type: "import",
      title: "Import pipeline completed",
      summary: "18 jobs ingested from greenhouse/linkedin feeds.",
      created_at: "2026-03-13T07:50:00Z"
    }
  ],
  notes: [
    "Summary is lightweight and optimized for quick retrospective review.",
    "Detailed analytics slices are intentionally deferred to a future analytics dashboard."
  ]
};

export const mockJobHistoryById: Record<string, JobHistoryApiContract> = {
  "job-1001": {
    job_id: "job-1001",
    generated_at: NOW,
    label: {
      latest: "Qualified",
      previous: "Stretch",
      changed: true,
      changed_at: "2026-03-13T09:40:00Z"
    },
    best_resume: {
      latest: "swe",
      previous: "ml",
      changed: true,
      changed_at: "2026-03-13T09:35:00Z"
    },
    overall_score: {
      latest: 0.86,
      previous: 0.79,
      changed: true,
      changed_at: "2026-03-13T09:40:00Z"
    },
    important_status_changes: [
      "Sponsorship confidence improved after legal signal extraction.",
      "Route ranking switched to SWE resume."
    ],
    latest_extraction_at: "2026-03-13T09:12:00Z",
    latest_scoring_at: "2026-03-13T09:40:00Z",
    latest_decision_at: "2026-03-13T09:41:00Z",
    timeline: [
      {
        event_id: "hist-1001-extract",
        type: "extraction",
        job_id: "job-1001",
        title: "Extraction completed",
        summary: "Sponsor evidence spans increased from 2 to 4.",
        created_at: "2026-03-13T09:12:00Z"
      },
      {
        event_id: "hist-1001-score",
        type: "scoring",
        job_id: "job-1001",
        title: "Score recomputed",
        summary: "Total score improved from 79 to 86.",
        created_at: "2026-03-13T09:40:00Z"
      },
      {
        event_id: "hist-1001-feedback",
        type: "feedback",
        job_id: "job-1001",
        title: "Feedback action recorded",
        summary: "User marked OA received.",
        created_at: "2026-03-13T10:20:00Z"
      }
    ]
  },
  "job-1002": {
    job_id: "job-1002",
    generated_at: NOW,
    label: {
      latest: "Stretch",
      previous: "Low Chance",
      changed: true,
      changed_at: "2026-03-13T10:45:00Z"
    },
    best_resume: {
      latest: "ml",
      previous: "ml",
      changed: false,
      changed_at: null
    },
    overall_score: {
      latest: 0.62,
      previous: 0.55,
      changed: true,
      changed_at: "2026-03-13T10:45:00Z"
    },
    important_status_changes: ["Sponsorship status remains unknown; still needs recruiter verification."],
    latest_extraction_at: "2026-03-13T10:10:00Z",
    latest_scoring_at: "2026-03-13T10:45:00Z",
    latest_decision_at: "2026-03-13T10:46:00Z",
    timeline: [
      {
        event_id: "hist-1002-score",
        type: "scoring",
        job_id: "job-1002",
        title: "Score recomputed",
        summary: "Skill-match uplift pushed overall score above stretch threshold.",
        created_at: "2026-03-13T10:45:00Z"
      }
    ]
  }
};
