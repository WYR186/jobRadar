"""
Manual adapter — for URLs that don't have a dedicated adapter yet.
Performs a basic HTTP fetch and returns raw HTML/text.
Phase 2 implementation.
"""
from __future__ import annotations

import re
from typing import Optional

import httpx

from core.adapters.base import SourceAdapter
from core.services.ingestion_service import ImportTextInput
from infra.logging_config import get_logger

logger = get_logger(__name__)


class ManualUrlAdapter(SourceAdapter):
    """
    Fallback adapter: fetches any URL via HTTP and extracts raw text.
    Does NOT do smart extraction — just gets the content.
    """

    source_name = "url_fetch"

    def can_handle(self, url: str) -> bool:
        return url.startswith("http://") or url.startswith("https://")

    def fetch(self, url: str) -> ImportTextInput:
        logger.info("manual_adapter_fetch", url=url)

        try:
            resp = httpx.get(url, timeout=15, follow_redirects=True, headers={
                "User-Agent": "Mozilla/5.0 (compatible; JobRadar/1.0)"
            })
            resp.raise_for_status()
        except httpx.HTTPError as e:
            logger.warning("fetch_failed", url=url, error=str(e))
            # Return minimal stub so the job is still created (worker can retry)
            return ImportTextInput(
                title="[Fetch failed — pending retry]",
                company="[Unknown]",
                raw_text="",
                source="url_fetch",
                source_url=url,
            )

        raw_text = _strip_html(resp.text)
        title = _extract_title(resp.text) or "[Pending extraction]"
        company = "[Pending extraction]"

        return ImportTextInput(
            title=title,
            company=company,
            raw_text=raw_text[:50000],  # cap at 50k chars
            source="url_fetch",
            source_url=url,
        )


def _strip_html(html: str) -> str:
    """Very basic HTML stripping — good enough for raw text storage."""
    text = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"&nbsp;", " ", text)
    text = re.sub(r"&amp;", "&", text)
    text = re.sub(r"&lt;", "<", text)
    text = re.sub(r"&gt;", ">", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _extract_title(html: str) -> Optional[str]:
    """Extract page <title> tag."""
    m = re.search(r"<title[^>]*>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip()[:200]
    return None
