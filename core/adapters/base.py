"""
Base adapter interface for job source ingestion.

Each source (LinkedIn, Greenhouse, Lever, Handshake, etc.) gets its own adapter.
All adapters must produce an ImportTextInput for the IngestionService.

Phase 2: Interface only. ManualAdapter is the only real implementation.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from core.services.ingestion_service import ImportTextInput


class SourceAdapter(ABC):
    """
    Abstract base for all source adapters.

    An adapter is responsible for:
    1. Fetching raw content from a source URL
    2. Extracting minimal metadata (title, company, location)
    3. Returning an ImportTextInput for the IngestionService

    The IngestionService then handles normalization, dedup, and persistence.
    """

    source_name: str  # e.g. "linkedin", "greenhouse", "lever"

    @abstractmethod
    def can_handle(self, url: str) -> bool:
        """Return True if this adapter can handle the given URL."""
        ...

    @abstractmethod
    def fetch(self, url: str) -> ImportTextInput:
        """
        Fetch and extract minimal data from the URL.
        Should not do deep extraction — that's the extraction pipeline's job.
        """
        ...


class AdapterRegistry:
    """Registry of all available source adapters."""

    def __init__(self):
        self._adapters: list[SourceAdapter] = []

    def register(self, adapter: SourceAdapter) -> None:
        self._adapters.append(adapter)

    def find(self, url: str) -> Optional[SourceAdapter]:
        for adapter in self._adapters:
            if adapter.can_handle(url):
                return adapter
        return None


# Global registry
registry = AdapterRegistry()
