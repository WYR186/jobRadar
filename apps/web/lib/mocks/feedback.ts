import type { FeedbackEventApiContract } from "@/lib/types/contracts";

export const mockFeedbackEventsByJobId: Record<string, FeedbackEventApiContract[]> = {
  "job-1001": [
    {
      event_id: "fb-1001-1",
      schema_version: "1.0",
      job_id: "job-1001",
      user_id: "default",
      action: "oa_received",
      resume_used: "res-001",
      notes: "OA received within 24h after application.",
      created_at: "2026-03-13T10:20:00Z"
    },
    {
      event_id: "fb-1001-0",
      schema_version: "1.0",
      job_id: "job-1001",
      user_id: "default",
      action: "applied",
      resume_used: "res-001",
      notes: "Applied with SWE resume.",
      created_at: "2026-03-12T21:15:00Z"
    }
  ],
  "job-1002": [
    {
      event_id: "fb-1002-0",
      schema_version: "1.0",
      job_id: "job-1002",
      user_id: "default",
      action: "skipped",
      resume_used: null,
      notes: "Skipped until sponsorship is clarified.",
      created_at: "2026-03-12T22:30:00Z"
    }
  ]
};
