"""Tests for data schemas."""
import pytest
from agentslr.schemas import (
    Article, ScreeningResult, ScreeningDecision, ExtractionResult,
    QualityAssessment, RiskLevel, SynthesisReport,
)


class TestArticle:
    def test_to_dict(self):
        a = Article(pmid="123", title="Test", abstract="Abs")
        d = a.to_dict()
        assert d["pmid"] == "123"

    def test_from_dict(self):
        a = Article.from_dict({"pmid": "456", "title": "T", "abstract": "A"})
        assert a.pmid == "456"

    def test_from_dict_ignores_extra(self):
        a = Article.from_dict({"pmid": "1", "title": "T", "abstract": "A", "extra": "x"})
        assert a.pmid == "1"


class TestScreeningResult:
    def test_to_dict(self):
        r = ScreeningResult("1", ScreeningDecision.INCLUDE, reasoning="Good study")
        d = r.to_dict()
        assert d["decision"] == "include"

    def test_exclude(self):
        r = ScreeningResult("2", ScreeningDecision.EXCLUDE)
        assert r.decision == ScreeningDecision.EXCLUDE


class TestQualityAssessment:
    def test_score_all_low(self):
        q = QualityAssessment(
            "1", RiskLevel.LOW, RiskLevel.LOW, RiskLevel.LOW,
            RiskLevel.LOW, RiskLevel.LOW, RiskLevel.LOW,
        )
        assert q.score == 5

    def test_score_all_high(self):
        q = QualityAssessment("1")
        assert q.score == 0

    def test_to_dict(self):
        q = QualityAssessment("1", overall_risk=RiskLevel.LOW)
        d = q.to_dict()
        assert d["overall_risk"] == "low"


class TestSynthesisReport:
    def test_to_json(self):
        r = SynthesisReport("ebola", "What is CFR?", total_included=5)
        j = r.to_json()
        assert "ebola" in j
        assert '"total_included": 5' in j
