"""Resume schema contracts."""
from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

SCHEMA_VERSION = "1.0"


class ResumeVariant(str):
    """Resume variant label, e.g. swe, ml, data, systems."""
    pass


class ResumeFeatureSet(BaseModel):
    """Extracted features from a resume for matching and routing."""

    schema_version: str = Field(default=SCHEMA_VERSION)
    feature_version: str = Field(default="0.1")

    resume_id: str
    variant: str = Field(..., description="Resume variant label: swe | ml | data | systems")

    # Skills
    skills: list[str] = Field(default_factory=list)
    languages: list[str] = Field(default_factory=list)
    frameworks: list[str] = Field(default_factory=list)

    # Experience
    total_experience_years: Optional[float] = None
    education_level: Optional[str] = None
    gpa: Optional[float] = None
    university: Optional[str] = None
    major: Optional[str] = None

    # Domain signals
    domains: list[str] = Field(default_factory=list)  # e.g. ["ml", "systems"]

    # Metadata
    extracted_at: datetime = Field(default_factory=datetime.utcnow)
