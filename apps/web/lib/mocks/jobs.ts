import type { JobDetailContract, JobListItemContract } from "@/lib/types/contracts";

const NOW = "2026-03-13T12:00:00Z";

export const mockJobListContracts: JobListItemContract[] = [
  {
    job: {
      schema_version: "1.0",
      id: "job-1001",
      source: "greenhouse",
      source_url: "https://boards.greenhouse.io/stripe/jobs/123",
      source_job_id: "gh-123",
      title: "Software Engineer Intern (Backend)",
      company: "Stripe",
      location: "San Francisco, CA",
      remote: false,
      job_type: "intern",
      level: "intern",
      sponsorship_status: "confirmed",
      sponsorship_notes: "JD says candidates on temporary visas are welcome.",
      us_work_auth_required: true,
      raw_description: null,
      normalized_description: null,
      tech_stack: ["Java", "Kotlin", "PostgreSQL"],
      domains: ["backend", "payments", "distributed-systems"],
      teams: ["Risk"],
      posted_at: "2026-03-09T00:00:00Z",
      expires_at: null,
      created_at: NOW,
      updated_at: NOW
    },
    score: {
      schema_version: "1.0",
      scoring_version: "0.1",
      job_id: "job-1001",
      resume_id: "res-001",
      total_score: 0.86,
      breakdown: {
        sponsorship_score: 0.95,
        skill_match_score: 0.83,
        domain_match_score: 0.84,
        level_match_score: 0.91,
        recency_score: 0.79,
        sponsorship_reason: "Explicitly mentions visa support for qualified candidates.",
        skill_match_reason: "Strong overlap on Java backend and scalable API work.",
        recommended_resume_reason: "SWE resume highlights production backend projects."
      },
      recommended_resume_id: "res-001",
      recommended_resume_variant: "swe",
      worth_applying: true,
      priority: "high",
      scored_at: NOW
    },
    role_bucket: "swe",
    remote_type: "hybrid",
    red_flags: ["Office-first policy may reduce flexibility."],
    sponsor_evidence: [
      "Temporary work authorization language appears in qualification section.",
      "Historical sponsor footprint based on prior filings."
    ]
  },
  {
    job: {
      schema_version: "1.0",
      id: "job-1002",
      source: "linkedin",
      source_url: "https://www.linkedin.com/jobs/view/987",
      source_job_id: "li-987",
      title: "ML Engineer, New Grad",
      company: "Nimbus Labs",
      location: "Seattle, WA",
      remote: true,
      job_type: "new_grad",
      level: "entry",
      sponsorship_status: "unknown",
      sponsorship_notes: "No explicit mention of sponsorship in JD.",
      us_work_auth_required: true,
      raw_description: null,
      normalized_description: null,
      tech_stack: ["Python", "PyTorch", "AWS"],
      domains: ["ml", "infra"],
      teams: ["Applied AI"],
      posted_at: "2026-03-11T00:00:00Z",
      expires_at: null,
      created_at: NOW,
      updated_at: NOW
    },
    score: {
      schema_version: "1.0",
      scoring_version: "0.1",
      job_id: "job-1002",
      resume_id: "res-002",
      total_score: 0.62,
      breakdown: {
        sponsorship_score: 0.5,
        skill_match_score: 0.76,
        domain_match_score: 0.7,
        level_match_score: 0.65,
        recency_score: 0.82,
        sponsorship_reason: "Sponsorship signal missing; risk unresolved.",
        skill_match_reason: "Good match with model deployment coursework.",
        recommended_resume_reason: "ML resume emphasizes PyTorch and inference latency work."
      },
      recommended_resume_id: "res-002",
      recommended_resume_variant: "ml",
      worth_applying: true,
      priority: "normal",
      scored_at: NOW
    },
    role_bucket: "ml",
    remote_type: "remote",
    red_flags: ["Sponsorship policy not stated."],
    sponsor_evidence: [
      "JD includes US work authorization requirement.",
      "No explicit visa policy in legal section."
    ]
  },
  {
    job: {
      schema_version: "1.0",
      id: "job-1003",
      source: "lever",
      source_url: "https://jobs.example.com/456",
      source_job_id: "lv-456",
      title: "Platform Engineer",
      company: "Federal Systems Contractor",
      location: "Austin, TX",
      remote: false,
      job_type: "full_time",
      level: "entry",
      sponsorship_status: "denied",
      sponsorship_notes: "Must be US Citizen per program requirement.",
      us_work_auth_required: true,
      raw_description: null,
      normalized_description: null,
      tech_stack: ["Go", "Kubernetes", "Terraform"],
      domains: ["systems", "devops"],
      teams: ["Cloud Platform"],
      posted_at: "2026-03-07T00:00:00Z",
      expires_at: null,
      created_at: NOW,
      updated_at: NOW
    },
    score: {
      schema_version: "1.0",
      scoring_version: "0.1",
      job_id: "job-1003",
      resume_id: "res-004",
      total_score: 0.35,
      breakdown: {
        sponsorship_score: 0.05,
        skill_match_score: 0.71,
        domain_match_score: 0.66,
        level_match_score: 0.6,
        recency_score: 0.74,
        sponsorship_reason: "Explicit US citizenship requirement.",
        skill_match_reason: "Strong systems and infra fit, but auth block dominates.",
        recommended_resume_reason: "Systems resume is best fit technically."
      },
      recommended_resume_id: "res-004",
      recommended_resume_variant: "systems",
      worth_applying: false,
      priority: "low",
      scored_at: NOW
    },
    role_bucket: "systems",
    remote_type: "onsite",
    red_flags: ["US citizenship required.", "No visa sponsorship permitted."],
    sponsor_evidence: [
      "Job legal section states citizenship requirement.",
      "Security clearance pathway unavailable for F1 candidates."
    ]
  },
  {
    job: {
      schema_version: "1.0",
      id: "job-1004",
      source: "manual",
      source_url: "https://careers.apolloai.com/jobs/321",
      source_job_id: "manual-321",
      title: "Data Engineer Intern",
      company: "Apollo AI",
      location: "New York, NY",
      remote: true,
      job_type: "intern",
      level: "intern",
      sponsorship_status: "likely",
      sponsorship_notes: "Team historically files H1B; current posting omits details.",
      us_work_auth_required: true,
      raw_description: null,
      normalized_description: null,
      tech_stack: ["Python", "Spark", "dbt", "Snowflake"],
      domains: ["data", "analytics"],
      teams: ["Growth Analytics"],
      posted_at: "2026-03-12T00:00:00Z",
      expires_at: null,
      created_at: NOW,
      updated_at: NOW
    },
    score: {
      schema_version: "1.0",
      scoring_version: "0.1",
      job_id: "job-1004",
      resume_id: "res-003",
      total_score: 0.74,
      breakdown: {
        sponsorship_score: 0.68,
        skill_match_score: 0.78,
        domain_match_score: 0.82,
        level_match_score: 0.89,
        recency_score: 0.93,
        sponsorship_reason: "Likely sponsor based on prior cases, but no JD confirmation.",
        skill_match_reason: "Strong overlap on Spark ETL and analytics pipeline tooling.",
        recommended_resume_reason: "Data resume contains nearest project and internship signals."
      },
      recommended_resume_id: "res-003",
      recommended_resume_variant: "data",
      worth_applying: true,
      priority: "normal",
      scored_at: NOW
    },
    role_bucket: "data",
    remote_type: "hybrid",
    red_flags: ["Sponsorship is inferred, not explicitly confirmed."],
    sponsor_evidence: [
      "Historically sponsored filings found for this employer.",
      "JD does not contain explicit denial language."
    ]
  }
];

export const mockJobDetailsById: Record<string, JobDetailContract> = {
  "job-1001": {
    job: mockJobListContracts[0].job,
    extraction: {
      schema_version: "1.0",
      extractor_version: "0.1",
      job_id: "job-1001",
      sponsorship_status: "confirmed",
      sponsorship_confidence: 0.93,
      sponsorship_notes: "Temporary visa candidates accepted for internship pipeline.",
      tech_stack: ["Java", "Kotlin", "PostgreSQL", "Kafka"],
      domains: ["backend", "distributed-systems", "risk"],
      level: "intern",
      job_type: "intern",
      required_skills: ["Java", "SQL", "distributed systems"],
      preferred_skills: ["Kotlin", "Kafka"],
      min_experience_years: null,
      extraction_method: "hybrid",
      extracted_at: NOW,
      raw_signals: {
        sections_scanned: ["qualifications", "legal"],
        matching_phrases: ["temporary work authorization", "CPT/OPT"]
      }
    },
    score: mockJobListContracts[0].score,
    jd_summary:
      "Backend internship focused on high-throughput service development, risk tooling, and production reliability. Role expects strong CS fundamentals and hands-on API or data pipeline project experience.",
    red_flags: mockJobListContracts[0].red_flags,
    sponsor_evidence: mockJobListContracts[0].sponsor_evidence,
    raw_notes: [
      "Recruiting season closes early; apply within 5 days.",
      "Hybrid requirement is 3 days/week onsite.",
      "Preferred but not required: prior internship in fintech."
    ]
  },
  "job-1002": {
    job: mockJobListContracts[1].job,
    extraction: {
      schema_version: "1.0",
      extractor_version: "0.1",
      job_id: "job-1002",
      sponsorship_status: "unknown",
      sponsorship_confidence: 0.54,
      sponsorship_notes: "No sponsorship statement in the posting.",
      tech_stack: ["Python", "PyTorch", "Kubernetes", "AWS"],
      domains: ["ml", "platform"],
      level: "entry",
      job_type: "new_grad",
      required_skills: ["Python", "deep learning", "MLOps basics"],
      preferred_skills: ["TorchServe", "feature stores"],
      min_experience_years: 0,
      extraction_method: "rule_based",
      extracted_at: NOW,
      raw_signals: {
        sections_scanned: ["requirements", "benefits"],
        missing_fields: ["visa policy"]
      }
    },
    score: mockJobListContracts[1].score,
    jd_summary:
      "Entry-level ML engineer role focused on model lifecycle ownership, from training pipelines to deployment observability. High ownership but visa policy is not transparent in current JD.",
    red_flags: mockJobListContracts[1].red_flags,
    sponsor_evidence: mockJobListContracts[1].sponsor_evidence,
    raw_notes: [
      "Team is hiring rapidly after new funding round.",
      "No recruiter response SLA listed.",
      "Potentially broad scope for a new grad role."
    ]
  },
  "job-1003": {
    job: mockJobListContracts[2].job,
    extraction: {
      schema_version: "1.0",
      extractor_version: "0.1",
      job_id: "job-1003",
      sponsorship_status: "denied",
      sponsorship_confidence: 0.99,
      sponsorship_notes: "Requires US citizenship and clearance eligibility.",
      tech_stack: ["Go", "Kubernetes", "Terraform"],
      domains: ["systems", "cloud"],
      level: "entry",
      job_type: "full_time",
      required_skills: ["Go", "Linux", "IaC"],
      preferred_skills: ["FedRAMP", "public sector cloud"],
      min_experience_years: 1,
      extraction_method: "rule_based",
      extracted_at: NOW,
      raw_signals: {
        sections_scanned: ["clearance requirement", "legal"],
        matching_phrases: ["US Citizen", "security clearance"]
      }
    },
    score: mockJobListContracts[2].score,
    jd_summary:
      "Platform engineering role on regulated workloads with strict identity requirements. Technical alignment exists, but immigration constraints are explicitly blocking for F1 candidates.",
    red_flags: mockJobListContracts[2].red_flags,
    sponsor_evidence: mockJobListContracts[2].sponsor_evidence,
    raw_notes: [
      "Role supports defense-adjacent systems.",
      "Visa transfer and OPT are not accepted.",
      "Fast rejection likely for non-citizen applicants."
    ]
  },
  "job-1004": {
    job: mockJobListContracts[3].job,
    extraction: {
      schema_version: "1.0",
      extractor_version: "0.1",
      job_id: "job-1004",
      sponsorship_status: "likely",
      sponsorship_confidence: 0.72,
      sponsorship_notes: "Inferred from hiring history and legal wording.",
      tech_stack: ["Python", "Spark", "dbt", "Snowflake", "Airflow"],
      domains: ["data", "analytics", "pipelines"],
      level: "intern",
      job_type: "intern",
      required_skills: ["SQL", "Python", "ETL"],
      preferred_skills: ["dbt", "Snowflake", "dashboarding"],
      min_experience_years: null,
      extraction_method: "hybrid",
      extracted_at: NOW,
      raw_signals: {
        sections_scanned: ["requirements", "equal opportunity"],
        inferred_from: ["historical sponsorship", "auth wording"]
      }
    },
    score: mockJobListContracts[3].score,
    jd_summary:
      "Internship for building data quality and growth analytics pipelines. Good fit for data-focused resume, with moderate sponsorship uncertainty that still needs recruiter confirmation.",
    red_flags: mockJobListContracts[3].red_flags,
    sponsor_evidence: mockJobListContracts[3].sponsor_evidence,
    raw_notes: [
      "Interviews include SQL live exercise.",
      "Role can convert to New Grad based on internship outcome.",
      "Sponsorship policy should be validated in first recruiter call."
    ]
  }
};
