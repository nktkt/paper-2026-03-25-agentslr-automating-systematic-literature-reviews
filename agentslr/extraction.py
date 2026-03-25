"""Data extraction agent for structured epidemiological information.

Extracts three categories of data from included studies:
1. Parameters: CFR, incubation period, serial interval, R0
2. Models: mathematical/statistical model details
3. Outbreaks: outbreak-specific data (location, dates, cases)
"""

import json
from typing import List, Optional

from .agents import BaseAgent, LLMClient
from .schemas import Article, ExtractionResult
from .config import PathogenConfig


EXTRACTION_PROMPT = """You are an expert epidemiologist extracting structured data from a research article.

PATHOGEN: {pathogen}

ARTICLE:
Title: {title}
Abstract: {abstract}
{full_text_section}

Extract the following epidemiological information. If a field is not reported, use null.

Respond in JSON format:
{{
    "study_design": "RCT/cohort/case-control/cross-sectional/case-series/modeling/other",
    "country": "country name",
    "sample_size": integer or null,
    "population": "description of study population",
    "pathogen": "{pathogen}",
    "outbreak_year": "year(s) of outbreak studied",
    "outcome_measures": ["list of outcome measures"],
    "key_findings": "brief summary of main findings",
    "case_fatality_rate": float (0-1) or null,
    "incubation_period": "X-Y days or mean X days" or null,
    "serial_interval": "X-Y days" or null,
    "basic_reproduction_number": "X.X (CI: X.X-X.X)" or null,
    "attack_rate": float (0-1) or null,
    "model_type": "type of model if applicable" or "",
    "model_assumptions": "key assumptions if modeling study" or ""
}}"""


class ExtractionAgent(BaseAgent):
    """Agent for extracting structured epidemiological data from articles."""

    def __init__(self, client: LLMClient, config: PathogenConfig):
        super().__init__(client, name="extraction")
        self.config = config

    def extract(self, article: Article) -> ExtractionResult:
        """Extract structured data from an article.

        Args:
            article: Article with text content.

        Returns:
            ExtractionResult with structured fields.
        """
        full_text_section = ""
        if article.full_text:
            full_text_section = f"Full text (excerpt):\n{article.full_text[:6000]}"

        prompt = EXTRACTION_PROMPT.format(
            pathogen=self.config.name,
            title=article.title,
            abstract=article.abstract,
            full_text_section=full_text_section,
        )

        response = self._call_llm(prompt, json_mode=True)
        return self._parse_extraction_response(article.pmid, response.content)

    def extract_batch(self, articles: List[Article]) -> List[ExtractionResult]:
        """Extract data from a batch of articles."""
        return [self.extract(article) for article in articles]

    def _parse_extraction_response(
        self, article_id: str, content: str,
    ) -> ExtractionResult:
        """Parse LLM response into ExtractionResult."""
        try:
            data = json.loads(content)
            return ExtractionResult(
                article_id=article_id,
                study_design=data.get("study_design", ""),
                country=data.get("country", ""),
                sample_size=data.get("sample_size"),
                population=data.get("population", ""),
                pathogen=data.get("pathogen", self.config.name),
                outbreak_year=str(data.get("outbreak_year", "")),
                outcome_measures=data.get("outcome_measures", []),
                key_findings=data.get("key_findings", ""),
                case_fatality_rate=data.get("case_fatality_rate"),
                incubation_period=str(data.get("incubation_period") or ""),
                serial_interval=str(data.get("serial_interval") or ""),
                basic_reproduction_number=str(data.get("basic_reproduction_number") or ""),
                attack_rate=data.get("attack_rate"),
                model_type=data.get("model_type", ""),
                model_assumptions=data.get("model_assumptions", ""),
            )
        except (json.JSONDecodeError, KeyError, TypeError):
            return ExtractionResult(article_id=article_id, pathogen=self.config.name)
