import type { ResumeContract } from "@/lib/types/contracts";

export const mockResumeContracts: ResumeContract[] = [
  {
    id: "res-001",
    variant: "swe",
    is_active: true,
    file_name: "resume_swe_v3.pdf",
    last_uploaded_at: "2026-03-10T20:15:00Z",
    skill_tags: ["Java", "TypeScript", "PostgreSQL", "AWS"],
    target_roles: ["backend", "full-stack"],
    years_experience: 1.5
  },
  {
    id: "res-002",
    variant: "ml",
    is_active: true,
    file_name: "resume_ml_v2.pdf",
    last_uploaded_at: "2026-03-09T18:40:00Z",
    skill_tags: ["Python", "PyTorch", "MLOps", "NLP"],
    target_roles: ["ml-engineer", "applied-ai"],
    years_experience: 1
  },
  {
    id: "res-003",
    variant: "data",
    is_active: true,
    file_name: "resume_data_v1.pdf",
    last_uploaded_at: "2026-03-08T14:05:00Z",
    skill_tags: ["SQL", "dbt", "Spark", "Tableau"],
    target_roles: ["data-engineer", "analytics-engineer"],
    years_experience: 1.2
  },
  {
    id: "res-004",
    variant: "systems",
    is_active: false,
    file_name: "resume_systems_archived.pdf",
    last_uploaded_at: "2026-02-27T09:30:00Z",
    skill_tags: ["Go", "Linux", "Kubernetes", "Terraform"],
    target_roles: ["platform", "infra"],
    years_experience: 1.3
  }
];
