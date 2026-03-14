"""
Resume Router v1 — Phase 4.

For each active resume, computes a route score against the job.
Selects best_resume based on combined tech_fit + project_relevance.

Logic:
  1. Load all active resumes with their features
  2. For each resume: compute tech_fit + project_relevance
  3. Combine into route_score
  4. Select best resume
  5. Build explanation
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from core.schemas.scoring import ResumeRouteScore, TechFitScore, ProjectRelevanceScore
from core.schemas.extraction import ExtractionResult
from core.services.scoring_engine import compute_tech_fit, compute_project_relevance
from infra.db.models.resume import Resume, ResumeFeatures
from infra.logging_config import get_logger

logger = get_logger(__name__)

# Route score weights
W_TECH = 0.60
W_RELEVANCE = 0.40


class ResumeRouter:
    def __init__(self, db: Session):
        self.db = db

    def route(
        self,
        extraction: ExtractionResult,
        user_id: str = "default",
    ) -> tuple[list[ResumeRouteScore], str | None, str | None, str]:
        """
        Compute route scores for all active resumes.

        Returns:
            (route_scores, best_resume_id, best_resume_variant, best_reason)
        """
        resumes = (
            self.db.query(Resume)
            .filter(
                Resume.user_id == user_id,
                Resume.is_active == True,
            )
            .order_by(Resume.created_at.desc())
            .all()
        )

        if not resumes:
            logger.warning("resume_router_no_resumes")
            return [], None, None, "No active resumes found. Upload a resume to enable routing."

        route_scores: list[ResumeRouteScore] = []

        for resume in resumes:
            features = self._get_features(resume)

            tech_fit = compute_tech_fit(extraction, features)
            project_rel = compute_project_relevance(
                extraction,
                resume_variant=resume.variant,
                resume_domains=features.get("domains", []),
            )

            route_score = tech_fit.score * W_TECH + project_rel.score * W_RELEVANCE

            reasoning = self._build_reasoning(resume.variant, tech_fit, project_rel)

            route_scores.append(ResumeRouteScore(
                resume_id=resume.id,
                resume_variant=resume.variant,
                overall_route_score=round(route_score, 4),
                tech_fit=tech_fit,
                project_relevance=project_rel,
                reasoning=reasoning,
            ))

        # Sort by route score descending
        route_scores.sort(key=lambda r: r.overall_route_score, reverse=True)

        best = route_scores[0] if route_scores else None
        best_id = best.resume_id if best else None
        best_variant = best.resume_variant if best else None
        best_reason = best.reasoning if best else "No resumes available"

        if best and len(route_scores) > 1:
            second = route_scores[1]
            margin = best.overall_route_score - second.overall_route_score
            if margin < 0.05:
                best_reason += f" (close call vs '{second.resume_variant}' — margin: {margin:.2f})"

        logger.info(
            "resume_router_complete",
            resume_count=len(route_scores),
            best_variant=best_variant,
        )

        return route_scores, best_id, best_variant, best_reason

    def _get_features(self, resume: Resume) -> dict:
        """Extract feature dict from Resume + ResumeFeatures."""
        if resume.features:
            f = resume.features
            return {
                "skills": f.skills or [],
                "languages": f.languages or [],
                "frameworks": f.frameworks or [],
                "domains": f.domains or [],
                "total_experience_years": f.total_experience_years,
                "education_level": f.education_level,
            }
        # Fallback: infer from variant name
        domain_map = {
            "ml": ["ml", "data"],
            "data": ["data"],
            "systems": ["systems"],
            "swe": ["swe"],
        }
        return {
            "skills": [],
            "languages": [],
            "frameworks": [],
            "domains": domain_map.get(resume.variant, ["swe"]),
            "total_experience_years": None,
            "education_level": None,
        }

    def _build_reasoning(
        self,
        variant: str,
        tech_fit: TechFitScore,
        relevance: ProjectRelevanceScore,
    ) -> str:
        parts = []
        if tech_fit.matched_required:
            parts.append(f"matches required skills: {', '.join(tech_fit.matched_required[:4])}")
        if relevance.reason:
            parts.append(relevance.reason)
        if tech_fit.missed_required:
            missing = tech_fit.missed_required[:3]
            parts.append(f"missing: {', '.join(missing)}")
        return f"'{variant}' resume — " + "; ".join(parts) if parts else f"'{variant}' resume"
