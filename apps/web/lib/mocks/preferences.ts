import type { UserPreferencesContract } from "@/lib/types/contracts";

export const mockPreferencesContract: UserPreferencesContract = {
  schema_version: "1.0",
  user_id: "default",
  require_sponsorship: true,
  visa_status: "F1-OPT",
  target_job_types: ["intern", "new_grad"],
  target_domains: ["swe", "ml", "data"],
  target_locations: ["Chicago, IL", "Seattle, WA", "Remote (US)"],
  remote_ok: true,
  min_score_threshold: 0.58,
  blocked_companies: ["Stealth Crypto Startup"],
  blocked_keywords: ["clearance required", "US citizens only"],
  notification_channels: ["console", "email"],
  notify_above_score: 0.72,
  updated_at: "2026-03-12T22:00:00Z"
};
