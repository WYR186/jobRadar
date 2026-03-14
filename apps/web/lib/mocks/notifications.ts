import type { NotificationDigestContract, NotificationPayloadContract } from "@/lib/types/contracts";

export const mockNotificationAlerts: NotificationPayloadContract[] = [
  {
    schema_version: "1.0",
    notification_id: "ntf-9001",
    channel: "console",
    job_id: "job-1001",
    title: "Software Engineer Intern (Backend)",
    company: "Stripe",
    location: "San Francisco, CA",
    job_url: "https://boards.greenhouse.io/stripe/jobs/123",
    sponsorship_status: "confirmed",
    total_score: 0.86,
    recommended_resume: "swe",
    key_reasons: [
      "Sponsorship language is explicit.",
      "High match to backend project profile."
    ],
    sent_at: "2026-03-13T08:10:00Z",
    created_at: "2026-03-13T08:09:58Z"
  },
  {
    schema_version: "1.0",
    notification_id: "ntf-9002",
    channel: "email",
    job_id: "job-1004",
    title: "Data Engineer Intern",
    company: "Apollo AI",
    location: "New York, NY",
    job_url: "https://careers.apolloai.com/jobs/321",
    sponsorship_status: "likely",
    total_score: 0.74,
    recommended_resume: "data",
    key_reasons: [
      "Strong data-pipeline alignment.",
      "Recent posting with intern-friendly scope."
    ],
    sent_at: "2026-03-13T07:45:00Z",
    created_at: "2026-03-13T07:44:58Z"
  },
  {
    schema_version: "1.0",
    notification_id: "ntf-9003",
    channel: "console",
    job_id: "job-1002",
    title: "ML Engineer, New Grad",
    company: "Nimbus Labs",
    location: "Seattle, WA",
    job_url: "https://www.linkedin.com/jobs/view/987",
    sponsorship_status: "unknown",
    total_score: 0.62,
    recommended_resume: "ml",
    key_reasons: [
      "Strong ML stack overlap.",
      "Sponsorship still needs clarification."
    ],
    sent_at: "2026-03-12T21:30:00Z",
    created_at: "2026-03-12T21:29:56Z"
  }
];

export const mockLatestDigest: NotificationDigestContract = {
  digest_id: "digest-2026-03-13-am",
  generated_at: "2026-03-13T09:00:00Z",
  items: [
    {
      job_id: "job-1001",
      title: "Software Engineer Intern (Backend)",
      company: "Stripe",
      total_score: 0.86,
      reason: "High score + confirmed sponsorship"
    },
    {
      job_id: "job-1004",
      title: "Data Engineer Intern",
      company: "Apollo AI",
      total_score: 0.74,
      reason: "Data resume fit and fresh posting"
    },
    {
      job_id: "job-1002",
      title: "ML Engineer, New Grad",
      company: "Nimbus Labs",
      total_score: 0.62,
      reason: "Skill alignment; pending sponsorship validation"
    }
  ]
};
