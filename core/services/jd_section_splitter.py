"""
JD Section Splitter — splits raw job description text into logical sections.

Strategy:
  1. Normalize whitespace and encoding
  2. Look for section headers using pattern matching
  3. Split text at each header boundary
  4. Assign a JDSection label to each chunk
  5. Return dict[section_name → text]

Design notes:
  - Prioritizes stability over NLP complexity
  - Returns "misc" for unrecognized content
  - All matching is case-insensitive
  - Short sections (<20 chars) are merged into the previous section
"""
from __future__ import annotations

import re
from typing import Optional


# ------------------------------------------------------------------
# Section header patterns
# Format: (section_name, [regex patterns for headers])
# ------------------------------------------------------------------
SECTION_PATTERNS: list[tuple[str, list[str]]] = [
    ("work_auth", [
        r"work\s+authoriz",
        r"visa\s+sponsorship",
        r"immigration",
        r"legal\s+authorization",
        r"citizenship\s+requirement",
        r"work\s+eligibility",
        r"authorization\s+to\s+work",
    ]),
    ("responsibilities", [
        r"what\s+you.ll\s+do",
        r"what\s+you\s+will\s+do",
        r"your\s+role",
        r"your\s+responsibilities",
        r"role\s+responsibilities",
        r"job\s+responsibilities",
        r"^responsibilities",
        r"key\s+responsibilities",
        r"primary\s+responsibilities",
        r"day.to.day",
        r"in\s+this\s+role",
        r"what\s+you.ll\s+be\s+doing",
        r"duties\s+and\s+responsibilities",
    ]),
    ("requirements", [
        r"^requirements",
        r"basic\s+qualifications",
        r"minimum\s+qualifications",
        r"required\s+qualifications",
        r"what\s+we.re\s+looking\s+for",
        r"what\s+you.ll\s+need",
        r"what\s+you\s+need",
        r"must\s+have",
        r"you\s+have",
        r"you\s+bring",
        r"skills\s+and\s+experience",
        r"experience\s+required",
        r"required\s+skills",
    ]),
    ("preferred", [
        r"preferred\s+qualifications",
        r"nice\s+to\s+have",
        r"bonus\s+points",
        r"plus\s+if\s+you",
        r"additional\s+qualifications",
        r"preferred\s+skills",
        r"would\s+be\s+great\s+if",
        r"^preferred",
    ]),
    ("education", [
        r"education\s+requirements",
        r"educational\s+background",
        r"degree\s+requirements",
        r"academic\s+requirements",
    ]),
    ("benefits", [
        r"^benefits",
        r"what\s+we\s+offer",
        r"we\s+offer",
        r"perks\s+and\s+benefits",
        r"why\s+join\s+us",
        r"compensation\s+and\s+benefits",
        r"total\s+rewards",
        r"our\s+benefits",
    ]),
    ("company", [
        r"about\s+(us|the\s+company|our\s+company|acme|\w+)",
        r"who\s+we\s+are",
        r"our\s+mission",
        r"company\s+overview",
        r"our\s+company",
        r"about\s+the\s+role",
        r"overview",
    ]),
]

# Compiled patterns: (section_name, compiled_regex)
_COMPILED: list[tuple[str, re.Pattern]] = [
    (section, re.compile("|".join(patterns), re.IGNORECASE | re.MULTILINE))
    for section, patterns in SECTION_PATTERNS
]

# Header line detector: a line that looks like a section header
_HEADER_LINE = re.compile(
    r"^[\s]*([A-Z][A-Za-z\s/&(),-]{2,60})\s*[:\-–—]?\s*$",
    re.MULTILINE
)


def split_jd_sections(raw_text: str) -> dict[str, str]:
    """
    Split a JD into logical sections.

    Returns:
        dict mapping section_name → section_text
        Always includes "misc" key for unclassified content.
        Always includes "full" key with cleaned full text.
    """
    if not raw_text or not raw_text.strip():
        return {"misc": "", "full": ""}

    cleaned = _clean_text(raw_text)

    # Find all candidate header positions
    splits = _find_splits(cleaned)

    # Build section chunks
    chunks = _build_chunks(cleaned, splits)

    # Merge small chunks into previous section
    chunks = _merge_small_chunks(chunks, min_chars=30)

    # Build result dict
    result: dict[str, str] = {"full": cleaned}
    seen_sections: dict[str, list[str]] = {}

    for section_name, text in chunks:
        text = text.strip()
        if not text:
            continue
        if section_name not in seen_sections:
            seen_sections[section_name] = []
        seen_sections[section_name].append(text)

    for section, texts in seen_sections.items():
        result[section] = "\n\n".join(texts)

    if "misc" not in result:
        result["misc"] = ""

    return result


def _clean_text(text: str) -> str:
    """Normalize whitespace and basic encoding."""
    # Normalize unicode dashes and quotes
    text = text.replace("\u2013", "-").replace("\u2014", "-")
    text = text.replace("\u2018", "'").replace("\u2019", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("\u00a0", " ")  # non-breaking space
    # Normalize multiple blank lines to double newline
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Normalize Windows line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # Strip trailing whitespace from lines
    lines = [line.rstrip() for line in text.split("\n")]
    return "\n".join(lines).strip()


def _classify_header(header_text: str) -> str:
    """Classify a header line into a section name."""
    for section_name, pattern in _COMPILED:
        if pattern.search(header_text):
            return section_name
    return "misc"


def _find_splits(text: str) -> list[tuple[int, int, str]]:
    """
    Find header positions in text.
    Returns list of (start, end, section_name).
    """
    splits: list[tuple[int, int, str]] = []

    # Strategy 1: look for lines that match our known header patterns
    for match in _HEADER_LINE.finditer(text):
        header_text = match.group(1).strip()
        if len(header_text) < 3:
            continue
        section = _classify_header(header_text)
        splits.append((match.start(), match.end(), section))

    # Deduplicate overlapping spans (keep first occurrence)
    seen_positions: set[int] = set()
    deduped: list[tuple[int, int, str]] = []
    for start, end, section in sorted(splits, key=lambda x: x[0]):
        if start not in seen_positions:
            seen_positions.add(start)
            deduped.append((start, end, section))

    return deduped


def _build_chunks(text: str, splits: list[tuple[int, int, str]]) -> list[tuple[str, str]]:
    """Split text into (section_name, text) chunks using header positions."""
    if not splits:
        return [("misc", text)]

    chunks: list[tuple[str, str]] = []

    # Content before first header → misc
    first_start = splits[0][0]
    if first_start > 0:
        prefix = text[:first_start].strip()
        if prefix:
            chunks.append(("misc", prefix))

    for i, (start, end, section) in enumerate(splits):
        next_start = splits[i + 1][0] if i + 1 < len(splits) else len(text)
        chunk_text = text[end:next_start].strip()
        chunks.append((section, chunk_text))

    return chunks


def _merge_small_chunks(
    chunks: list[tuple[str, str]], min_chars: int = 30
) -> list[tuple[str, str]]:
    """Merge very short chunks into the previous chunk."""
    if not chunks:
        return chunks
    result: list[tuple[str, str]] = [chunks[0]]
    for section, text in chunks[1:]:
        if len(text) < min_chars and result:
            prev_section, prev_text = result[-1]
            result[-1] = (prev_section, prev_text + "\n" + text)
        else:
            result.append((section, text))
    return result
