import type {
  ExportArchiveCenterApiContract,
  ExportDecisionSummaryApiContract,
  ArchiveDecisionSnapshotApiContract,
  FrontendBoundaryApiContract
} from "@/lib/types/contracts";

const NOW = "2026-03-13T12:00:00Z";

export const mockExportDecisionSummaries: ExportDecisionSummaryApiContract[] = [
  {
    export_id: "exp-2026-03-13-decision-digest",
    generated_at: "2026-03-13T11:55:00Z",
    format: "json",
    scope: "latest_digest",
    item_count: 3,
    includes: ["class_label", "sponsor_status", "best_resume", "top_reasons", "red_flags"],
    preview_lines: [
      "Stripe SWE Intern · Qualified · 86",
      "Apollo AI Data Intern · Stretch · 74",
      "Nimbus ML New Grad · Stretch · 62"
    ],
    download_url: null,
    source_label: "digest-export",
    status: "ready"
  },
  {
    export_id: "exp-2026-03-13-feedback-summary",
    generated_at: "2026-03-13T11:40:00Z",
    format: "csv",
    scope: "feedback_summary",
    item_count: 3,
    includes: ["action", "created_at", "job_id", "resume_used", "notes"],
    preview_lines: [
      "oa_received,2026-03-13T10:20:00Z,job-1001,res-001",
      "applied,2026-03-12T21:15:00Z,job-1001,res-001",
      "skipped,2026-03-12T22:30:00Z,job-1002,"
    ],
    download_url: null,
    source_label: "feedback-export",
    status: "ready"
  }
];

export const mockArchiveDecisionSnapshots: ArchiveDecisionSnapshotApiContract[] = [
  {
    snapshot_id: "arc-job-1001-2026-03-13-0941",
    archived_at: "2026-03-13T09:41:00Z",
    job_id: "job-1001",
    title: "Software Engineer Intern (Backend)",
    company: "Stripe",
    class_label: "Qualified",
    sponsorship_status: "confirmed",
    best_resume: "swe",
    total_score: 0.86,
    reason_summary: "Confirmed sponsorship and backend match; promoted from Stretch.",
    source: "archive-api"
  },
  {
    snapshot_id: "arc-job-1002-2026-03-13-1046",
    archived_at: "2026-03-13T10:46:00Z",
    job_id: "job-1002",
    title: "ML Engineer, New Grad",
    company: "Nimbus Labs",
    class_label: "Stretch",
    sponsorship_status: "unknown",
    best_resume: "ml",
    total_score: 0.62,
    reason_summary: "Upgraded from Low Chance after scoring refresh; sponsorship still unclear.",
    source: "archive-api"
  }
];

export const mockFrontendBoundaries: FrontendBoundaryApiContract = {
  ownership_mode: "personal",
  export_support: "partial",
  archive_support: "partial",
  current_scope: [
    "single-user dashboard workflow",
    "decision detail with feedback loop",
    "digest/alerts visibility with sponsor-aware context",
    "lightweight export/archive previews"
  ],
  future_ready: [
    "stable export download URLs from backend",
    "archive snapshots as immutable review records",
    "provider/channel abstraction for notifications",
    "ownership-readiness hints for eventual multi-user evolution"
  ],
  not_supported: [
    "auth / account management",
    "org/team collaboration workflows",
    "billing / tenant administration"
  ],
  feature_flags: {
    export_ui: true,
    archive_ui: true,
    boundary_hints: true
  },
  notes: [
    "Product remains personal-first in v8.",
    "UI exposes readiness hints without claiming multi-user support."
  ]
};

export const mockExportArchiveCenter: ExportArchiveCenterApiContract = {
  exports: mockExportDecisionSummaries,
  latest_export: mockExportDecisionSummaries[0],
  archived_decisions: mockArchiveDecisionSnapshots,
  digest_snapshots: [
    {
      digest_id: "digest-2026-03-13-am",
      generated_at: "2026-03-13T09:00:00Z",
      items: [
        {
          job_id: "job-1001",
          title: "Software Engineer Intern (Backend)",
          company: "Stripe",
          total_score: 0.86,
          reason: "High score + confirmed sponsorship",
          classification: "Qualified",
          sponsorship_status: "confirmed",
          best_resume: "swe",
          top_reasons: ["Explicit visa support", "Strong backend fit"]
        },
        {
          job_id: "job-1004",
          title: "Data Engineer Intern",
          company: "Apollo AI",
          total_score: 0.74,
          reason: "Strong data pipeline overlap",
          classification: "Stretch",
          sponsorship_status: "likely",
          best_resume: "data",
          top_reasons: ["Fresh posting", "Good role alignment"]
        }
      ]
    },
    {
      digest_id: "digest-2026-03-12-pm",
      generated_at: "2026-03-12T21:00:00Z",
      items: [
        {
          job_id: "job-1002",
          title: "ML Engineer, New Grad",
          company: "Nimbus Labs",
          total_score: 0.62,
          reason: "Skill match with sponsorship uncertainty",
          classification: "Low Chance",
          sponsorship_status: "unknown",
          best_resume: "ml",
          top_reasons: ["ML stack fit", "sponsorship unknown"]
        }
      ]
    }
  ],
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
        created_at: "2026-03-13T10:20:00Z",
        notes: "OA received within 24h."
      },
      {
        event_id: "fb-1001-0",
        job_id: "job-1001",
        action: "applied",
        created_at: "2026-03-12T21:15:00Z",
        notes: "Applied with SWE resume."
      },
      {
        event_id: "fb-1002-0",
        job_id: "job-1002",
        action: "skipped",
        created_at: "2026-03-12T22:30:00Z",
        notes: "Skipped pending sponsor clarity."
      }
    ]
  },
  boundaries: mockFrontendBoundaries,
  notes: [
    `Archive/export center generated at ${NOW}.`,
    "Snapshots are preview-level and not a document management system."
  ]
};
