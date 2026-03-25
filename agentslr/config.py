"""Configuration for AgentSLR pipeline."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


WHO_PRIORITY_PATHOGENS = [
    "marburg", "ebola", "lassa", "sars", "zika",
    "nipah", "rvf", "cchf", "mers",
]

DEFAULT_INCLUSION_CRITERIA = [
    "Original research article with empirical data",
    "Human subjects or human-derived data",
    "Published in a peer-reviewed journal",
    "Reports epidemiological parameters or outbreak data",
    "Written in English",
]

DEFAULT_EXCLUSION_CRITERIA = [
    "Editorial, opinion piece, or commentary without data",
    "Review article without original analysis",
    "Non-peer-reviewed source",
    "Animal-only study with no human relevance",
    "Duplicate publication",
]


@dataclass
class LLMConfig:
    """LLM API configuration."""
    model: str = "gpt-4o"
    api_base: str = "https://api.openai.com/v1"
    api_key: str = ""  # Set via environment variable
    temperature: float = 0.1
    max_tokens: int = 4096
    timeout: int = 120


@dataclass
class PathogenConfig:
    """Configuration for a specific pathogen review."""
    name: str = "ebola"
    search_query: str = ""
    inclusion_criteria: List[str] = field(default_factory=lambda: DEFAULT_INCLUSION_CRITERIA.copy())
    exclusion_criteria: List[str] = field(default_factory=lambda: DEFAULT_EXCLUSION_CRITERIA.copy())
    max_articles: int = 500
    extraction_fields: List[str] = field(default_factory=lambda: [
        "study_design", "country", "sample_size", "population", "pathogen",
        "outbreak_year", "outcome_measures", "case_fatality_rate",
        "incubation_period", "serial_interval", "basic_reproduction_number",
    ])

    def __post_init__(self):
        if not self.search_query:
            self.search_query = (
                f'("{self.name}"[Title/Abstract] OR "{self.name} virus"[Title/Abstract]) '
                f'AND ("epidemiology"[MeSH] OR "outbreak"[Title/Abstract] OR '
                f'"transmission"[Title/Abstract]) AND "humans"[MeSH]'
            )


@dataclass
class PipelineConfig:
    """Full pipeline configuration."""
    pathogen: PathogenConfig = field(default_factory=PathogenConfig)
    llm: LLMConfig = field(default_factory=LLMConfig)
    screening_confidence_threshold: float = 0.7
    use_chain_of_thought: bool = True
    max_concurrent_requests: int = 5
    output_dir: str = "output"


def get_pathogen_config(name: str) -> PathogenConfig:
    """Get a pre-configured PathogenConfig for a WHO priority pathogen."""
    if name not in WHO_PRIORITY_PATHOGENS:
        raise ValueError(f"Unknown pathogen: {name}. Choose from {WHO_PRIORITY_PATHOGENS}")
    return PathogenConfig(name=name)
