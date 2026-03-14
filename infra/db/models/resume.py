from datetime import datetime
from sqlalchemy import String, Text, Float, DateTime, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from infra.db.base import Base


class Resume(Base):
    __tablename__ = "resumes"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(64), default="default")
    variant: Mapped[str] = mapped_column(String(64), nullable=False)  # swe | ml | data | systems
    filename: Mapped[str | None] = mapped_column(String(512))
    file_path: Mapped[str | None] = mapped_column(Text)
    raw_text: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(default=True)
    content_hash: Mapped[str | None] = mapped_column(String(64))
    file_size: Mapped[int | None] = mapped_column()
    mime_type: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    features: Mapped["ResumeFeatures | None"] = relationship(back_populates="resume", uselist=False)


class ResumeFeatures(Base):
    __tablename__ = "resume_features"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    resume_id: Mapped[str] = mapped_column(String(64), ForeignKey("resumes.id"), nullable=False, unique=True)
    schema_version: Mapped[str] = mapped_column(String(16), default="1.0")
    feature_version: Mapped[str] = mapped_column(String(32), default="0.1")

    skills: Mapped[list] = mapped_column(JSON, default=list)
    languages: Mapped[list] = mapped_column(JSON, default=list)
    frameworks: Mapped[list] = mapped_column(JSON, default=list)
    domains: Mapped[list] = mapped_column(JSON, default=list)

    total_experience_years: Mapped[float | None] = mapped_column(Float)
    education_level: Mapped[str | None] = mapped_column(String(64))
    gpa: Mapped[float | None] = mapped_column(Float)
    university: Mapped[str | None] = mapped_column(String(256))
    major: Mapped[str | None] = mapped_column(String(256))

    extracted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    resume: Mapped["Resume"] = relationship(back_populates="features")
