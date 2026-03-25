"""Tests for extraction agent."""
import json
import pytest
from agentslr.agents import LLMClient
from agentslr.extraction import ExtractionAgent
from agentslr.schemas import Article
from agentslr.config import PathogenConfig


def mock_extraction(prompt, system=""):
    return json.dumps({
        "study_design": "cohort",
        "country": "Sierra Leone",
        "sample_size": 200,
        "population": "Confirmed Ebola cases",
        "pathogen": "ebola",
        "outbreak_year": "2014-2016",
        "outcome_measures": ["CFR", "incubation period"],
        "key_findings": "CFR was 40%",
        "case_fatality_rate": 0.40,
        "incubation_period": "8-12 days",
        "serial_interval": "14-21 days",
        "basic_reproduction_number": "1.7 (CI: 1.4-2.0)",
        "attack_rate": None,
        "model_type": "",
        "model_assumptions": "",
    })


@pytest.fixture
def article():
    return Article(pmid="PM001", title="Ebola in Sierra Leone", abstract="200 confirmed cases.")


class TestExtractionAgent:
    def test_extract(self, article):
        client = LLMClient(mock_fn=mock_extraction)
        agent = ExtractionAgent(client, PathogenConfig(name="ebola"))
        result = agent.extract(article)
        assert result.study_design == "cohort"
        assert result.country == "Sierra Leone"
        assert result.sample_size == 200
        assert result.case_fatality_rate == 0.40
        assert result.pathogen == "ebola"

    def test_batch(self, article):
        client = LLMClient(mock_fn=mock_extraction)
        agent = ExtractionAgent(client, PathogenConfig(name="ebola"))
        results = agent.extract_batch([article, article])
        assert len(results) == 2

    def test_malformed(self, article):
        client = LLMClient(mock_fn=lambda p, s="": "bad json")
        agent = ExtractionAgent(client, PathogenConfig(name="ebola"))
        result = agent.extract(article)
        assert result.article_id == "PM001"
        assert result.pathogen == "ebola"
