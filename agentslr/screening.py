"""Screening agent for title/abstract and full-text evaluation.

Implements two-stage screening:
1. Title/abstract screening: fast triage based on metadata
2. Full-text screening: detailed evaluation of included articles

Uses chain-of-thought prompting for transparent decision-making.
"""

import json
from typing import List, Optional

from .agents import BaseAgent, LLMClient
from .schemas import Article, ScreeningResult, ScreeningDecision
from .config import PathogenConfig


ABSTRACT_SCREENING_PROMPT = """You are an epidemiology expert conducting a systematic literature review.

Evaluate the following article for inclusion based on these criteria.

INCLUSION CRITERIA:
{inclusion_criteria}

EXCLUSION CRITERIA:
{exclusion_criteria}

ARTICLE:
Title: {title}
Abstract: {abstract}
Year: {year}
Journal: {journal}

Think step by step about each criterion, then provide your decision.

Respond in JSON format:
{{
    "reasoning": "Your step-by-step reasoning",
    "decision": "include" or "exclude",
    "criteria_met": ["list of inclusion criteria met"],
    "criteria_not_met": ["list of criteria not met"],
    "confidence": 0.0 to 1.0
}}"""

FULLTEXT_SCREENING_PROMPT = """You are an epidemiology expert conducting full-text screening.

INCLUSION CRITERIA:
{inclusion_criteria}

EXCLUSION CRITERIA:
{exclusion_criteria}

ARTICLE FULL TEXT (excerpt):
{full_text}

Evaluate whether this article should be included in the systematic review.

Respond in JSON format:
{{
    "reasoning": "Detailed reasoning about relevance and quality",
    "decision": "include" or "exclude",
    "criteria_met": ["criteria met"],
    "criteria_not_met": ["criteria not met"],
    "confidence": 0.0 to 1.0
}}"""


class ScreeningAgent(BaseAgent):
    """Agent for screening articles against inclusion/exclusion criteria."""

    def __init__(self, client: LLMClient, config: PathogenConfig):
        super().__init__(client, name="screening")
        self.config = config

    def screen_abstract(self, article: Article) -> ScreeningResult:
        """Screen an article based on title and abstract.

        Args:
            article: Article to screen.

        Returns:
            ScreeningResult with decision and reasoning.
        """
        prompt = ABSTRACT_SCREENING_PROMPT.format(
            inclusion_criteria="\n".join(f"- {c}" for c in self.config.inclusion_criteria),
            exclusion_criteria="\n".join(f"- {c}" for c in self.config.exclusion_criteria),
            title=article.title,
            abstract=article.abstract,
            year=article.year,
            journal=article.journal,
        )

        response = self._call_llm(prompt, json_mode=True)
        return self._parse_screening_response(article.pmid, response.content, "abstract")

    def screen_fulltext(self, article: Article) -> ScreeningResult:
        """Screen an article based on full text.

        Args:
            article: Article with full_text populated.

        Returns:
            ScreeningResult with decision and reasoning.
        """
        text = article.full_text[:8000] if article.full_text else article.abstract
        prompt = FULLTEXT_SCREENING_PROMPT.format(
            inclusion_criteria="\n".join(f"- {c}" for c in self.config.inclusion_criteria),
            exclusion_criteria="\n".join(f"- {c}" for c in self.config.exclusion_criteria),
            full_text=text,
        )

        response = self._call_llm(prompt, json_mode=True)
        return self._parse_screening_response(article.pmid, response.content, "fulltext")

    def screen_batch(
        self, articles: List[Article], stage: str = "abstract",
    ) -> List[ScreeningResult]:
        """Screen a batch of articles.

        Args:
            articles: List of articles.
            stage: "abstract" or "fulltext".

        Returns:
            List of ScreeningResult objects.
        """
        results = []
        for article in articles:
            if stage == "abstract":
                result = self.screen_abstract(article)
            else:
                result = self.screen_fulltext(article)
            results.append(result)
        return results

    def _parse_screening_response(
        self, article_id: str, content: str, stage: str,
    ) -> ScreeningResult:
        """Parse LLM response into ScreeningResult."""
        try:
            data = json.loads(content)
            decision_str = data.get("decision", "exclude").lower()
            decision = ScreeningDecision.INCLUDE if decision_str == "include" else ScreeningDecision.EXCLUDE

            return ScreeningResult(
                article_id=article_id,
                decision=decision,
                stage=stage,
                reasoning=data.get("reasoning", ""),
                criteria_met=data.get("criteria_met", []),
                criteria_not_met=data.get("criteria_not_met", []),
                confidence=float(data.get("confidence", 0.0)),
            )
        except (json.JSONDecodeError, KeyError, TypeError):
            return ScreeningResult(
                article_id=article_id,
                decision=ScreeningDecision.EXCLUDE,
                stage=stage,
                reasoning=f"Failed to parse LLM response: {content[:200]}",
                confidence=0.0,
            )
