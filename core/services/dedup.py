"""
Dedup Service v1 — prevents duplicate job imports.

Strategy (in priority order):
1. Exact URL match  → definite duplicate
2. Content hash match → definite duplicate (identical text)
3. Composite dedup key → probable duplicate (same company+title+location)

Dedup key format: "{normalized_company}|{normalized_title}|{normalized_location}"

This is v1: simple and practical. Future versions can use fuzzy matching.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

from sqlalchemy.orm import Session

from infra.db.models.job import Job, JobRawContent


@dataclass
class DedupResult:
    is_duplicate: bool
    existing_job_id: str = ""
    reason: str = ""


class DedupService:
    def __init__(self, db: Session):
        self.db = db

    def check_by_url(self, url: str, owner_user_id: str | None = None) -> DedupResult:
        """Check if a job with this exact source URL already exists for the same owner scope."""
        q = self.db.query(Job).filter(Job.source_url == url)
        if owner_user_id:
            q = q.filter(Job.owner_user_id == owner_user_id)
        existing = q.first()
        if existing:
            return DedupResult(is_duplicate=True, existing_job_id=existing.id, reason="url_match")
        return DedupResult(is_duplicate=False)

    def check_by_content_hash(self, content_hash: str, owner_user_id: str | None = None) -> DedupResult:
        """Check if a job with identical raw content already exists for the same owner scope."""
        q = self.db.query(Job).filter(Job.content_hash == content_hash)
        if owner_user_id:
            q = q.filter(Job.owner_user_id == owner_user_id)
        existing = q.first()
        if existing:
            return DedupResult(is_duplicate=True, existing_job_id=existing.id, reason="content_hash_match")
        return DedupResult(is_duplicate=False)

    def check_by_dedup_key(self, dedup_key: str, owner_user_id: str | None = None) -> DedupResult:
        """Check if a job with the same composite dedup key exists for the same owner scope."""
        q = self.db.query(Job).filter(Job.dedup_key == dedup_key)
        if owner_user_id:
            q = q.filter(Job.owner_user_id == owner_user_id)
        existing = q.first()
        if existing:
            return DedupResult(is_duplicate=True, existing_job_id=existing.id, reason="dedup_key_match")
        return DedupResult(is_duplicate=False)

    def build_dedup_key(self, canonical) -> str:
        """
        Build a composite dedup key from CanonicalJob.
        Format: "{company_norm}|{title_norm}|{location_norm}"
        """
        from core.services.normalization import normalize_company_for_dedup
        company = normalize_company_for_dedup(canonical.company)
        title = _normalize_title_for_dedup(canonical.title)
        location = _normalize_location_for_dedup(canonical.location)
        return f"{company}|{title}|{location}"


# ------------------------------------------------------------------
# Key-building helpers
# ------------------------------------------------------------------

def _normalize_title_for_dedup(title: str) -> str:
    if not title:
        return ""
    t = title.lower().strip()
    # Remove level indicators that vary across postings
    t = re.sub(r"\b(senior|sr\.?|junior|jr\.?|staff|principal|lead|i{1,3}|iv|v)\b", "", t)
    t = re.sub(r"[^\w\s]", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def _normalize_location_for_dedup(location: Optional[str]) -> str:
    if not location:
        return "unknown"
    loc = location.lower().strip()
    if re.search(r"\b(remote|wfh|distributed)\b", loc):
        return "remote"
    # Extract state/city only
    loc = re.sub(r"\b(usa|united states|us)\b", "", loc)
    loc = re.sub(r"[^\w\s,]", "", loc)
    loc = re.sub(r"\s+", " ", loc).strip()
    return loc or "unknown"
