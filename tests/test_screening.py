"""Tests for screening agent."""
import json
import pytest
from agentslr.agents import LLMClient
from agentslr.screening import ScreeningAgent
from agentslr.schemas import Article, ScreeningDecision
from agentslr.config import PathogenConfig


def mock_include(prompt, system=""):
    return json.dumps({
        "reasoning": "Meets all criteria",
        "decision": "include",
        "criteria_met": ["empirical data", "humans"],
        "criteria_not_met": [],
        "confidence": 0.95,
    })


def mock_exclude(prompt, system=""):
    return json.dumps({
        "reasoning": "Editorial without data",
        "decision": "exclude",
        "criteria_met": [],
        "criteria_not_met": ["No empirical data"],
        "confidence": 0.9,
    })


@pytest.fixture
def article():
    return Article(pmid="PM001", title="Ebola CFR study", abstract="We studied 200 Ebola cases.")


class TestScreeningAgent:
    def test_include(self, article):
        client = LLMClient(mock_fn=mock_include)
        agent = ScreeningAgent(client, PathogenConfig(name="ebola"))
        result = agent.screen_abstract(article)
        assert result.decision == ScreeningDecision.INCLUDE
        assert result.confidence > 0.5

    def test_exclude(self, article):
        client = LLMClient(mock_fn=mock_exclude)
        agent = ScreeningAgent(client, PathogenConfig(name="ebola"))
        result = agent.screen_abstract(article)
        assert result.decision == ScreeningDecision.EXCLUDE

    def test_batch(self, article):
        client = LLMClient(mock_fn=mock_include)
        agent = ScreeningAgent(client, PathogenConfig(name="ebola"))
        results = agent.screen_batch([article, article], "abstract")
        assert len(results) == 2

    def test_malformed_response(self, article):
        client = LLMClient(mock_fn=lambda p, s="": "not json")
        agent = ScreeningAgent(client, PathogenConfig(name="ebola"))
        result = agent.screen_abstract(article)
        assert result.decision == ScreeningDecision.EXCLUDE  # Safe default

    def test_fulltext_screening(self, article):
        client = LLMClient(mock_fn=mock_include)
        agent = ScreeningAgent(client, PathogenConfig(name="ebola"))
        result = agent.screen_fulltext(article)
        assert result.stage == "fulltext"
