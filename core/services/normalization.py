"""
Normalization Service — converts raw input into CanonicalJob.

Rules:
- Title: strip whitespace, title-case if ALL_CAPS
- Company: strip whitespace, remove common suffixes (Inc., LLC.) for dedup key only
- Location: detect remote signals
- Remote: detect from title/location text
- Job type: detect from title (intern, new grad, etc.)

This is a rule-based normalizer. LLM enhancement goes in Phase 4.
"""
from __future__ import annotations

import re
from datetime import datetime
from typing import Optional

from core.schemas.job import CanonicalJob, SponsorshipStatus, JobType, JobLevel


# Keywords for rule-based detection
_INTERN_KEYWORDS = re.compile(r"\b(intern|internship|co-?op)\b", re.IGNORECASE)
_NEW_GRAD_KEYWORDS = re.compile(r"\b(new\s*grad|new\s*graduate|university\s*grad|campus\s*hire|entry.level)\b", re.IGNORECASE)
_REMOTE_KEYWORDS = re.compile(r"\b(remote|work from home|wfh|distributed)\b", re.IGNORECASE)
_ONSITE_KEYWORDS = re.compile(r"\b(on-?site|in-?office|in person)\b", re.IGNORECASE)
_SPONSOR_DENY_KEYWORDS = re.compile(
    r"(will not.*sponsor|cannot.*sponsor|does not.*sponsor|no.*visa.*sponsor|not.*able.*sponsor|"
    r"must.*authorized.*work|must.*us.*citizen|must.*permanent.*resident|citizen.*only|"
    r"security.*clearance.*required)",
    re.IGNORECASE,
)
_SPONSOR_CONFIRM_KEYWORDS = re.compile(
    r"(will.*sponsor|visa.*sponsor|h.?1b.*sponsor|sponsor.*visa|we.*sponsor|"
    r"sponsorship.*available|immigration.*support)",
    re.IGNORECASE,
)


def normalize_job_input(
    job_id: str,
    title: str,
    company: str,
    raw_text: str,
    source: str,
    source_url: Optional[str] = None,
    apply_url: Optional[str] = None,
    location: Optional[str] = None,
    posted_at: Optional[datetime] = None,
    content_hash: Optional[str] = None,
    ingestion_method: str = "manual",
) -> CanonicalJob:
    """
    Normalize raw job input into CanonicalJob.
    Phase 2: rule-based only. LLM enhancement in Phase 4.
    """
    norm_title = _normalize_title(title)
    norm_company = _normalize_company(company)
    norm_location, remote = _normalize_location(location, raw_text, title)
    job_type = _detect_job_type(title, raw_text)
    sponsorship_status = _detect_sponsorship(raw_text)

    return CanonicalJob(
        id=job_id,
        source=source,
        source_url=source_url,
        apply_url=apply_url,
        title=norm_title,
        company=norm_company,
        location=norm_location,
        remote=remote,
        job_type=job_type,
        level=_job_type_to_level(job_type),
        sponsorship_status=sponsorship_status,
        raw_description=raw_text,
        posted_at=posted_at,
        content_hash=content_hash,
        ingestion_method=ingestion_method,
    )


# ------------------------------------------------------------------
# Internal normalizers
# ------------------------------------------------------------------

def _normalize_title(title: str) -> str:
    title = title.strip()
    if title == title.upper() and len(title) > 3:
        title = title.title()
    # Remove excessive whitespace
    title = re.sub(r"\s+", " ", title)
    return title


def _normalize_company(company: str) -> str:
    company = company.strip()
    company = re.sub(r"\s+", " ", company)
    return company


def _normalize_company_for_dedup(company: str) -> str:
    """More aggressive normalization for dedup key building."""
    c = _normalize_company(company).lower()
    # Remove common corporate suffixes
    c = re.sub(r"\b(inc\.?|llc\.?|ltd\.?|corp\.?|co\.?|group|technologies|technology|tech|labs?|ai)\b", "", c)
    c = re.sub(r"[^\w\s]", "", c)
    c = re.sub(r"\s+", " ", c).strip()
    return c


def _normalize_location(
    location: Optional[str],
    raw_text: str,
    title: str,
) -> tuple[Optional[str], Optional[bool]]:
    combined = " ".join(filter(None, [location, title, raw_text[:500] if raw_text else None]))

    remote = None
    if _REMOTE_KEYWORDS.search(combined):
        remote = True
    elif _ONSITE_KEYWORDS.search(combined):
        remote = False

    # Also check explicit "Remote" in location
    if location:
        if _REMOTE_KEYWORDS.search(location):
            remote = True

    norm_location = location.strip() if location else None
    return norm_location, remote


def _detect_job_type(title: str, raw_text: str) -> JobType:
    text = f"{title} {raw_text[:1000] if raw_text else ''}"
    if _INTERN_KEYWORDS.search(text):
        return JobType.INTERN
    if _NEW_GRAD_KEYWORDS.search(text):
        return JobType.NEW_GRAD
    return JobType.UNKNOWN


def _job_type_to_level(job_type: JobType) -> JobLevel:
    if job_type == JobType.INTERN:
        return JobLevel.INTERN
    if job_type == JobType.NEW_GRAD:
        return JobLevel.ENTRY
    return JobLevel.UNKNOWN


def _detect_sponsorship(raw_text: str) -> SponsorshipStatus:
    if not raw_text:
        return SponsorshipStatus.UNKNOWN
    text = raw_text[:3000]  # Only scan first 3k chars for performance
    if _SPONSOR_DENY_KEYWORDS.search(text):
        return SponsorshipStatus.DENIED
    if _SPONSOR_CONFIRM_KEYWORDS.search(text):
        return SponsorshipStatus.CONFIRMED
    return SponsorshipStatus.UNKNOWN


# Export for use in dedup
normalize_company_for_dedup = _normalize_company_for_dedup
