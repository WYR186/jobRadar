import type {
  ResumeApiItemContract,
  ResumeContract,
  ResumesListApiResponseContract
} from "@/lib/types/contracts";
import type { ResumeItemVM } from "@/lib/types/view-models";
import { ADAPTER_PLACEHOLDER_COPY } from "@/lib/adapters/copy";

export function adaptResumeFromMock(contract: ResumeContract): ResumeItemVM {
  return {
    id: contract.id,
    fileName: contract.file_name,
    variant: contract.variant,
    status: contract.is_active ? "active" : "inactive",
    updatedAt: contract.last_uploaded_at,
    targetRoles: contract.target_roles,
    skillTags: contract.skill_tags,
    yearsExperience: contract.years_experience,
    dataCompletenessNotes: []
  };
}

export function adaptResumesFromMock(contracts: ResumeContract[]): ResumeItemVM[] {
  return contracts.map(adaptResumeFromMock);
}

export function adaptResumeFromApi(contract: ResumeApiItemContract): ResumeItemVM {
  return {
    id: contract.id,
    fileName: contract.filename,
    variant: contract.variant,
    status: contract.is_active ? "active" : "inactive",
    updatedAt: contract.created_at,
    targetRoles: [],
    skillTags: [],
    yearsExperience: null,
    dataCompletenessNotes: [
      ADAPTER_PLACEHOLDER_COPY.resumeFeaturesPending
    ]
  };
}

export function adaptResumesFromApi(response: ResumesListApiResponseContract): ResumeItemVM[] {
  return response.items.map(adaptResumeFromApi);
}
