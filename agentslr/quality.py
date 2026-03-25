"""Quality assessment agent using Newcastle-Ottawa Scale / Cochrane RoB.

Evaluates risk of bias across domains: selection, performance,
detection, attrition, reporting bias.
"""

import json
from typing import List

from .agents import BaseAgent, LLMClient
from .schemas import Article, QualityAssessment, RiskLevel


QUALITY_PROMPT = """You are an expert in systematic review methodology.

Assess the risk of bias for the following study using the Newcastle-Ottawa Scale domains.

ARTICLE:
Title: {title}
Abstract: {abstract}
Study Design: {study_design}

For each domain, rate the risk as: "low", "moderate", "high", or "unclear".

Respond in JSON format:
{{
    "overall_risk": "low/moderate/high/unclear",
    "selection_bias": "low/moderate/high/unclear",
    "performance_bias": "low/moderate/high/unclear",
    "detection_bias": "low/moderate/high/unclear",
    "attrition_bias": "low/moderate/high/unclear",
    "reporting_bias": "low/moderate/high/unclear",
    "reasoning": "Explanation of assessment"
}}"""


class QualityAgent(BaseAgent):
    """Agent for study quality / risk-of-bias assessment."""

    def __init__(self, client: LLMClient):
        super().__init__(client, name="quality")

    def assess(self, article: Article, study_design: str = "") -> QualityAssessment:
        """Assess quality/risk-of-bias for a study.

        Args:
            article: Article to assess.
            study_design: Pre-extracted study design.

        Returns:
            QualityAssessment with domain-level ratings.
        """
        prompt = QUALITY_PROMPT.format(
            title=article.title,
            abstract=article.abstract,
            study_design=study_design or "Not specified",
        )

        response = self._call_llm(prompt, json_mode=True)
        return self._parse_quality_response(article.pmid, response.content)

    def assess_batch(
        self, articles: List[Article], study_designs: List[str] = None,
    ) -> List[QualityAssessment]:
        """Assess quality for a batch of articles."""
        if study_designs is None:
            study_designs = [""] * len(articles)
        return [
            self.assess(article, design)
            for article, design in zip(articles, study_designs)
        ]

    def _parse_quality_response(
        self, article_id: str, content: str,
    ) -> QualityAssessment:
        """Parse LLM response into QualityAssessment."""
        try:
            data = json.loads(content)

            def parse_risk(val: str) -> RiskLevel:
                mapping = {
                    "low": RiskLevel.LOW, "moderate": RiskLevel.MODERATE,
                    "high": RiskLevel.HIGH, "unclear": RiskLevel.UNCLEAR,
                }
                return mapping.get(str(val).lower(), RiskLevel.UNCLEAR)

            return QualityAssessment(
                article_id=article_id,
                overall_risk=parse_risk(data.get("overall_risk", "unclear")),
                selection_bias=parse_risk(data.get("selection_bias", "unclear")),
                performance_bias=parse_risk(data.get("performance_bias", "unclear")),
                detection_bias=parse_risk(data.get("detection_bias", "unclear")),
                attrition_bias=parse_risk(data.get("attrition_bias", "unclear")),
                reporting_bias=parse_risk(data.get("reporting_bias", "unclear")),
                reasoning=data.get("reasoning", ""),
            )
        except (json.JSONDecodeError, KeyError, TypeError):
            return QualityAssessment(article_id=article_id)
