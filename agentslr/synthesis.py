"""Synthesis agent for generating the final systematic review report.

Produces a PRISMA-compliant narrative synthesis including:
- Summary of included studies
- Key epidemiological findings by parameter
- Quality assessment summary
- Limitations and recommendations
"""

import json
from typing import List

from .agents import BaseAgent, LLMClient
from .schemas import ExtractionResult, QualityAssessment, SynthesisReport


SYNTHESIS_PROMPT = """You are a senior epidemiologist writing a systematic review report.

PATHOGEN: {pathogen}
RESEARCH QUESTION: {research_question}

INCLUDED STUDIES ({num_studies} total):
{study_summaries}

QUALITY ASSESSMENT SUMMARY:
{quality_summary}

Write a structured narrative synthesis covering:
1. Overview of included studies
2. Key epidemiological parameters found (CFR, incubation, R0, etc.)
3. Geographic and temporal distribution
4. Quality of evidence
5. Limitations
6. Recommendations for future research

Respond in JSON format:
{{
    "narrative_summary": "Full narrative synthesis text",
    "key_findings": ["finding 1", "finding 2", ...],
    "limitations": ["limitation 1", "limitation 2", ...]
}}"""


class SynthesisAgent(BaseAgent):
    """Agent for generating systematic review reports."""

    def __init__(self, client: LLMClient):
        super().__init__(client, name="synthesis")

    def synthesize(
        self,
        pathogen: str,
        research_question: str,
        extractions: List[ExtractionResult],
        quality_assessments: List[QualityAssessment],
        total_retrieved: int = 0,
        total_screened: int = 0,
    ) -> SynthesisReport:
        """Generate a synthesis report.

        Args:
            pathogen: Pathogen name.
            research_question: Research question.
            extractions: Data extraction results.
            quality_assessments: Quality assessments.
            total_retrieved: Total articles from search.
            total_screened: Total articles screened.

        Returns:
            SynthesisReport with narrative and findings.
        """
        study_summaries = self._format_studies(extractions)
        quality_summary = self._format_quality(quality_assessments)

        prompt = SYNTHESIS_PROMPT.format(
            pathogen=pathogen,
            research_question=research_question,
            num_studies=len(extractions),
            study_summaries=study_summaries,
            quality_summary=quality_summary,
        )

        response = self._call_llm(prompt, json_mode=True)

        report = SynthesisReport(
            pathogen=pathogen,
            research_question=research_question,
            total_retrieved=total_retrieved,
            total_screened=total_screened,
            total_included=len(extractions),
            total_excluded=total_screened - len(extractions),
            extraction_results=extractions,
            quality_assessments=quality_assessments,
        )

        try:
            data = json.loads(response.content)
            report.narrative_summary = data.get("narrative_summary", "")
            report.key_findings = data.get("key_findings", [])
            report.limitations = data.get("limitations", [])
        except (json.JSONDecodeError, TypeError):
            report.narrative_summary = response.content

        return report

    def _format_studies(self, extractions: List[ExtractionResult]) -> str:
        lines = []
        for i, ext in enumerate(extractions, 1):
            parts = [f"Study {i} ({ext.article_id}):"]
            if ext.study_design:
                parts.append(f"  Design: {ext.study_design}")
            if ext.country:
                parts.append(f"  Country: {ext.country}")
            if ext.sample_size:
                parts.append(f"  N={ext.sample_size}")
            if ext.case_fatality_rate is not None:
                parts.append(f"  CFR: {ext.case_fatality_rate:.1%}")
            if ext.incubation_period:
                parts.append(f"  Incubation: {ext.incubation_period}")
            if ext.basic_reproduction_number:
                parts.append(f"  R0: {ext.basic_reproduction_number}")
            if ext.key_findings:
                parts.append(f"  Findings: {ext.key_findings[:200]}")
            lines.append("\n".join(parts))
        return "\n\n".join(lines) if lines else "No studies available."

    def _format_quality(self, assessments: List[QualityAssessment]) -> str:
        if not assessments:
            return "No quality assessments available."
        counts = {"low": 0, "moderate": 0, "high": 0, "unclear": 0}
        for a in assessments:
            counts[a.overall_risk.value] = counts.get(a.overall_risk.value, 0) + 1
        return (
            f"Total assessed: {len(assessments)}. "
            f"Low risk: {counts['low']}, Moderate: {counts['moderate']}, "
            f"High: {counts['high']}, Unclear: {counts['unclear']}"
        )
