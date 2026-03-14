"""
Skills extractor — detects tech stack, programming languages, frameworks, domains.

Two-pass approach:
  1. Scan requirements/preferred sections first (high confidence)
  2. Scan full text as fallback (lower confidence)

Domain detection:
  Based on skill clusters: ML/AI skills → "ml", Systems skills → "systems", etc.
"""
from __future__ import annotations

import re
from core.services.extractors.base import BaseExtractor
from core.schemas.extraction import EvidenceSpan


# ------------------------------------------------------------------ #
#  Skill definitions                                                   #
# ------------------------------------------------------------------ #

LANGUAGES = {
    "Python", "Java", "C++", "C#", "C", "Go", "Golang", "Rust", "TypeScript",
    "JavaScript", "Scala", "Kotlin", "Swift", "R", "MATLAB", "Julia", "SQL",
    "Bash", "Shell", "Ruby", "PHP", "Perl", "Haskell", "OCaml", "F#",
    "Assembly", "VHDL", "Verilog", "SystemVerilog", "CUDA",
}

FRAMEWORKS_AND_TOOLS = {
    # Web
    "React", "Angular", "Vue", "Next.js", "Svelte", "Django", "FastAPI",
    "Flask", "Spring", "Node.js", "Express", "Rails", "Laravel", "ASP.NET",
    # ML/AI
    "PyTorch", "TensorFlow", "Keras", "scikit-learn", "XGBoost", "LightGBM",
    "HuggingFace", "Transformers", "JAX", "Flax", "LangChain", "OpenAI",
    "ONNX", "TensorRT", "MLflow", "Weights & Biases", "W&B",
    # Data
    "Spark", "Hadoop", "Kafka", "Airflow", "dbt", "Flink", "Hive",
    "Databricks", "Snowflake", "dask", "Ray", "Prefect",
    # Infra / DevOps
    "Kubernetes", "Docker", "Terraform", "Ansible", "Jenkins", "GitHub Actions",
    "CircleCI", "Helm", "Prometheus", "Grafana", "Datadog",
    # Databases
    "PostgreSQL", "MySQL", "MongoDB", "Redis", "Elasticsearch", "Cassandra",
    "DynamoDB", "BigQuery", "Redshift", "ClickHouse",
    # Cloud
    "AWS", "GCP", "Azure", "S3", "EC2", "Lambda", "GKE", "EKS", "AKS",
}

# Domain signals: skill → domain
DOMAIN_SIGNALS: dict[str, str] = {
    "PyTorch": "ml", "TensorFlow": "ml", "Keras": "ml", "scikit-learn": "ml",
    "XGBoost": "ml", "LightGBM": "ml", "HuggingFace": "ml", "Transformers": "ml",
    "JAX": "ml", "MLflow": "ml", "W&B": "ml", "LangChain": "ml",
    "Spark": "data", "Airflow": "data", "dbt": "data", "Kafka": "data",
    "Databricks": "data", "Snowflake": "data", "BigQuery": "data", "Flink": "data",
    "React": "swe", "Angular": "swe", "Vue": "swe", "Node.js": "swe",
    "Django": "swe", "FastAPI": "swe", "Spring": "swe",
    "CUDA": "systems", "VHDL": "systems", "Verilog": "systems",
    "Kubernetes": "infra", "Terraform": "infra", "Docker": "infra",
}

# Domain keyword patterns
DOMAIN_PATTERNS: dict[str, list[str]] = {
    "ml": [
        r"\bmachine\s+learning\b", r"\bdeep\s+learning\b", r"\bartificial\s+intelligence\b",
        r"\bneural\s+network", r"\bllm\b", r"\blarge\s+language\s+model", r"\bnlp\b",
        r"\bcomputer\s+vision\b", r"\brecommendation\s+system", r"\brl\b",
        r"\breinforcement\s+learning\b", r"\bmodel\s+training\b", r"\bml\s+engineer",
    ],
    "data": [
        r"\bdata\s+engineer", r"\bdata\s+pipeline", r"\bdata\s+warehouse",
        r"\betl\b", r"\banalytics\s+engineer", r"\bdata\s+platform",
    ],
    "systems": [
        r"\boperating\s+system", r"\bkernel\b", r"\bembedded\b", r"\bfirmware\b",
        r"\bsystems?\s+programming", r"\blow.level\b", r"\bperformance.critical",
        r"\bnetwork\s+engineer", r"\bdistributed\s+systems?", r"\bconcurrency\b",
    ],
    "swe": [
        r"\bfull.?stack\b", r"\bbackend\b", r"\bfrontend\b", r"\bweb\s+development",
        r"\bapi\s+design", r"\bmicroservice", r"\brest\s+api",
    ],
}

_ALL_SKILLS_RE = re.compile(
    r"\b(" + "|".join(re.escape(s) for s in sorted(LANGUAGES | FRAMEWORKS_AND_TOOLS, key=len, reverse=True)) + r")\b",
    re.IGNORECASE
)

_DOMAIN_COMPILED: dict[str, re.Pattern] = {
    domain: re.compile("|".join(patterns), re.IGNORECASE)
    for domain, patterns in DOMAIN_PATTERNS.items()
}


class SkillsExtractor(BaseExtractor):
    def extract(self, section_map: dict[str, str]) -> tuple[list[EvidenceSpan], dict]:
        evidence: list[EvidenceSpan] = []
        required_skills: set[str] = set()
        preferred_skills: set[str] = set()
        all_skills: set[str] = set()

        # High-confidence: requirements section
        req_text = section_map.get("requirements", "")
        if req_text:
            for m in _ALL_SKILLS_RE.finditer(req_text):
                skill = _normalize_skill(m.group(0))
                required_skills.add(skill)
                all_skills.add(skill)

        # Medium-confidence: preferred section
        pref_text = section_map.get("preferred", "")
        if pref_text:
            for m in _ALL_SKILLS_RE.finditer(pref_text):
                skill = _normalize_skill(m.group(0))
                if skill not in required_skills:
                    preferred_skills.add(skill)
                all_skills.add(skill)

        # Fallback: scan full text
        full_text = section_map.get("full", "")
        if full_text:
            for m in _ALL_SKILLS_RE.finditer(full_text):
                skill = _normalize_skill(m.group(0))
                all_skills.add(skill)
                if skill not in required_skills and skill not in preferred_skills:
                    preferred_skills.add(skill)

        # Domain detection
        domains = _detect_domains(section_map, all_skills)

        # Build minimal evidence spans (just for required skills)
        if required_skills:
            evidence.append(EvidenceSpan(
                text=f"Required skills found: {', '.join(sorted(required_skills)[:10])}",
                section="requirements",
                signal_type="skills",
                confidence=0.85,
            ))

        return evidence, {
            "required_skills": sorted(required_skills),
            "preferred_skills": sorted(preferred_skills),
            "tech_stack": sorted(all_skills),
            "domains": domains,
        }


def _normalize_skill(s: str) -> str:
    """Normalize skill casing to canonical form."""
    lower = s.lower()
    for skill in sorted(LANGUAGES | FRAMEWORKS_AND_TOOLS, key=len, reverse=True):
        if skill.lower() == lower:
            return skill
    return s.title()


def _detect_domains(section_map: dict[str, str], skills: set[str]) -> list[str]:
    full = section_map.get("full", "")
    domains: set[str] = set()

    # From skill → domain mapping
    for skill in skills:
        for s in LANGUAGES | FRAMEWORKS_AND_TOOLS:
            if s.lower() == skill.lower() and s in DOMAIN_SIGNALS:
                domains.add(DOMAIN_SIGNALS[s])

    # From text patterns
    for domain, pattern in _DOMAIN_COMPILED.items():
        if pattern.search(full):
            domains.add(domain)

    return sorted(domains)
