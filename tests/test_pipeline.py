"""Tests for end-to-end pipeline."""
import json
import pytest
from agentslr.pipeline import AgentSLRPipeline
from agentslr.config import PipelineConfig, PathogenConfig
from agentslr.harvest import create_mock_articles


def mock_llm(prompt, system=""):
    """Mock LLM that returns appropriate JSON based on prompt content."""
    if "Evaluate the following article" in prompt or "full-text screening" in prompt:
        return json.dumps({
            "reasoning": "Relevant study",
            "decision": "include",
            "criteria_met": ["empirical data"],
            "criteria_not_met": [],
            "confidence": 0.9,
        })
    elif "Extract the following" in prompt:
        return json.dumps({
            "study_design": "cohort",
            "country": "DRC",
            "sample_size": 150,
            "population": "Confirmed cases",
            "pathogen": "ebola",
            "outbreak_year": "2018",
            "outcome_measures": ["CFR"],
            "key_findings": "CFR 35%",
            "case_fatality_rate": 0.35,
            "incubation_period": "6-12 days",
            "serial_interval": None,
            "basic_reproduction_number": "1.5",
            "attack_rate": None,
            "model_type": "",
            "model_assumptions": "",
        })
    elif "risk of bias" in prompt.lower() or "Assess the risk" in prompt:
        return json.dumps({
            "overall_risk": "moderate",
            "selection_bias": "low",
            "performance_bias": "moderate",
            "detection_bias": "low",
            "attrition_bias": "moderate",
            "reporting_bias": "low",
            "reasoning": "Reasonable methodology",
        })
    elif "synthesis" in prompt.lower() or "narrative" in prompt.lower():
        return json.dumps({
            "narrative_summary": "This review identified key epidemiological parameters.",
            "key_findings": ["CFR ranges from 25-50%", "R0 approximately 1.5-2.0"],
            "limitations": ["Limited sample sizes", "Geographic bias"],
        })
    return json.dumps({"result": "ok"})


def mock_harvest(query, max_articles):
    return create_mock_articles("ebola", count=5)


class TestPipeline:
    def test_full_run(self):
        config = PipelineConfig(pathogen=PathogenConfig(name="ebola"))
        pipeline = AgentSLRPipeline(config, mock_llm_fn=mock_llm, mock_harvest_fn=mock_harvest)
        report = pipeline.run()
        assert report.pathogen == "ebola"
        assert report.total_included > 0
        assert len(report.extraction_results) > 0
        assert len(report.quality_assessments) > 0

    def test_prisma_flow(self):
        config = PipelineConfig(pathogen=PathogenConfig(name="ebola"))
        pipeline = AgentSLRPipeline(config, mock_llm_fn=mock_llm, mock_harvest_fn=mock_harvest)
        pipeline.run()
        prisma = pipeline.get_prisma_flow()
        assert prisma.records_identified == 5
        assert prisma.studies_included > 0

    def test_report_json(self):
        config = PipelineConfig(pathogen=PathogenConfig(name="ebola"))
        pipeline = AgentSLRPipeline(config, mock_llm_fn=mock_llm, mock_harvest_fn=mock_harvest)
        report = pipeline.run()
        j = report.to_json()
        data = json.loads(j)
        assert data["pathogen"] == "ebola"
