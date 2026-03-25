"""Demo: AgentSLR pipeline with mock LLM."""
import json
from agentslr import AgentSLRPipeline, PipelineConfig, PathogenConfig, WHO_PRIORITY_PATHOGENS
from agentslr.harvest import create_mock_articles
from agentslr.evaluation import precision_recall_f1


def mock_llm(prompt, system=""):
    if "Evaluate" in prompt or "screening" in prompt.lower():
        return json.dumps({"reasoning": "Relevant", "decision": "include",
                           "criteria_met": ["data"], "criteria_not_met": [], "confidence": 0.9})
    elif "Extract" in prompt:
        return json.dumps({"study_design": "cohort", "country": "Guinea", "sample_size": 120,
                           "population": "Confirmed cases", "pathogen": "ebola",
                           "outbreak_year": "2014", "outcome_measures": ["CFR"],
                           "key_findings": "CFR 39%", "case_fatality_rate": 0.39,
                           "incubation_period": "6-12 days", "serial_interval": None,
                           "basic_reproduction_number": "1.8", "attack_rate": None,
                           "model_type": "", "model_assumptions": ""})
    elif "risk" in prompt.lower() or "Assess" in prompt:
        return json.dumps({"overall_risk": "low", "selection_bias": "low",
                           "performance_bias": "moderate", "detection_bias": "low",
                           "attrition_bias": "low", "reporting_bias": "low",
                           "reasoning": "Well-designed study"})
    elif "synthesis" in prompt.lower() or "narrative" in prompt.lower():
        return json.dumps({"narrative_summary": "This review found consistent CFR estimates.",
                           "key_findings": ["CFR 25-50%", "R0 1.5-2.5", "Incubation 6-12 days"],
                           "limitations": ["Small sample sizes"]})
    return json.dumps({"result": "ok"})


def main():
    print("=" * 60)
    print("AgentSLR Demo: Automated Systematic Literature Review")
    print("=" * 60)

    print(f"\nSupported pathogens: {WHO_PRIORITY_PATHOGENS}")

    config = PipelineConfig(pathogen=PathogenConfig(name="ebola", max_articles=8))
    pipeline = AgentSLRPipeline(
        config,
        mock_llm_fn=mock_llm,
        mock_harvest_fn=lambda q, n: create_mock_articles("ebola", count=n),
    )

    report = pipeline.run("What are the epidemiological parameters of Ebola virus disease?")

    print(f"\n--- Report Summary ---")
    print(f"Pathogen: {report.pathogen}")
    print(f"Included studies: {report.total_included}")
    print(f"Key findings: {report.key_findings}")
    print(f"Limitations: {report.limitations}")

    print(f"\n--- PRISMA Flow ---")
    print(pipeline.get_prisma_flow().to_text())

    # Mock evaluation
    print(f"\n--- Evaluation (mock) ---")
    pred = {"PM000001", "PM000002", "PM000003"}
    true = {"PM000001", "PM000002", "PM000004"}
    all_ids = {"PM000001", "PM000002", "PM000003", "PM000004", "PM000005"}
    metrics = precision_recall_f1(pred, true, all_ids)
    print(f"  Precision: {metrics['precision']:.2f}")
    print(f"  Recall: {metrics['recall']:.2f}")
    print(f"  F1: {metrics['f1']:.2f}")

    print("\n" + "=" * 60)
    print("Demo complete!")


if __name__ == "__main__":
    main()
