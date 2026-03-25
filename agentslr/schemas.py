"""Data schemas for epidemiological systematic literature reviews.

Defines structured data models for articles, screening decisions,
data extractions, and quality assessments used throughout the pipeline.
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional
from enum import Enum
import json


class ScreeningDecision(Enum):
    INCLUDE = "include"
    EXCLUDE = "exclude"
    UNCERTAIN = "uncertain"


class RiskLevel(Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    UNCLEAR = "unclear"


class StudyDesign(Enum):
    RCT = "rct"
    COHORT = "cohort"
    CASE_CONTROL = "case_control"
    CROSS_SECTIONAL = "cross_sectional"
    CASE_SERIES = "case_series"
    CASE_REPORT = "case_report"
    ECOLOGICAL = "ecological"
    MODELING = "modeling"
    OTHER = "other"


@dataclass
class Article:
    """A retrieved article from a literature database."""
    pmid: str = ""
    title: str = ""
    authors: List[str] = field(default_factory=list)
    abstract: str = ""
    journal: str = ""
    year: int = 0
    doi: str = ""
    full_text: str = ""
    keywords: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Article":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


@dataclass
class ScreeningResult:
    """Result of screening an article against inclusion/exclusion criteria."""
    article_id: str
    decision: ScreeningDecision
    stage: str = "abstract"  # "abstract" or "fulltext"
    reasoning: str = ""
    criteria_met: List[str] = field(default_factory=list)
    criteria_not_met: List[str] = field(default_factory=list)
    confidence: float = 0.0

    def to_dict(self) -> dict:
        d = asdict(self)
        d["decision"] = self.decision.value
        return d


@dataclass
class ExtractionResult:
    """Structured data extracted from a single study."""
    article_id: str
    study_design: str = ""
    country: str = ""
    sample_size: Optional[int] = None
    population: str = ""
    pathogen: str = ""
    outbreak_year: str = ""
    outcome_measures: List[str] = field(default_factory=list)
    key_findings: str = ""

    # Epidemiological parameters
    case_fatality_rate: Optional[float] = None
    incubation_period: str = ""
    serial_interval: str = ""
    basic_reproduction_number: str = ""
    attack_rate: Optional[float] = None

    # Model-specific
    model_type: str = ""
    model_assumptions: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class QualityAssessment:
    """Risk-of-bias / quality assessment for a study.

    Uses Newcastle-Ottawa Scale domains for observational studies.
    """
    article_id: str
    overall_risk: RiskLevel = RiskLevel.UNCLEAR
    selection_bias: RiskLevel = RiskLevel.UNCLEAR
    performance_bias: RiskLevel = RiskLevel.UNCLEAR
    detection_bias: RiskLevel = RiskLevel.UNCLEAR
    attrition_bias: RiskLevel = RiskLevel.UNCLEAR
    reporting_bias: RiskLevel = RiskLevel.UNCLEAR
    reasoning: str = ""

    def to_dict(self) -> dict:
        d = asdict(self)
        for k, v in d.items():
            if isinstance(v, RiskLevel):
                d[k] = v.value
        return d

    @property
    def score(self) -> int:
        """Numeric quality score (0-5). Low risk = 1 point per domain."""
        domains = [
            self.selection_bias, self.performance_bias,
            self.detection_bias, self.attrition_bias, self.reporting_bias,
        ]
        return sum(1 for d in domains if d == RiskLevel.LOW)


@dataclass
class SynthesisReport:
    """Final synthesis report for a systematic review."""
    pathogen: str
    research_question: str
    total_retrieved: int = 0
    total_screened: int = 0
    total_included: int = 0
    total_excluded: int = 0
    extraction_results: List[ExtractionResult] = field(default_factory=list)
    quality_assessments: List[QualityAssessment] = field(default_factory=list)
    narrative_summary: str = ""
    key_findings: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["extraction_results"] = [e.to_dict() if hasattr(e, "to_dict") else e
                                    for e in self.extraction_results]
        d["quality_assessments"] = [q.to_dict() if hasattr(q, "to_dict") else q
                                     for q in self.quality_assessments]
        return d

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, default=str)
