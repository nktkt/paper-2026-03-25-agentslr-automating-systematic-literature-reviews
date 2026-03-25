# AgentSLR: Automating Systematic Literature Reviews with Agentic AI

**Unofficial** implementation of [AgentSLR](https://arxiv.org/abs/2603.22327) (arXiv:2603.22327) by Padarha et al. (University of Oxford, 2026).

> **Disclaimer**: Independent reimplementation for educational purposes. Not affiliated with the original authors. See also: [Official repo](https://github.com/OxRML/AgentSLR).

## What This Implements

AgentSLR automates systematic literature reviews in epidemiology using LLM-powered agents. The pipeline covers the complete PRISMA workflow:

| Stage | Agent | Description |
|-------|-------|-------------|
| Harvest | `HarvestAgent` | PubMed article search and retrieval |
| Screening | `ScreeningAgent` | Title/abstract + full-text evaluation |
| Extraction | `ExtractionAgent` | Structured epidemiological data extraction |
| Quality | `QualityAgent` | Risk-of-bias assessment (Newcastle-Ottawa) |
| Synthesis | `SynthesisAgent` | PRISMA-compliant report generation |

Supports all **9 WHO-priority pathogens**: Marburg, Ebola, Lassa, SARS, Zika, Nipah, RVF, CCHF, MERS.

## Intentionally Omitted

- PDF OCR (paper uses Mistral OCR-3)
- Real LLM API calls in tests (fully mocked)
- Full PubMed integration (requires `biopython`)
- Meta-analytic pooled estimates
- Paper's exact F1/kappa scores (require real LLM + data)

## Project Structure

```
agentslr/
├── config.py        # Pathogen configs, LLM settings, I/E criteria
├── agents.py        # Base agent + OpenAI-compatible LLM client
├── harvest.py       # PubMed article retrieval
├── screening.py     # Title/abstract + full-text screening
├── extraction.py    # Structured epidemiological data extraction
├── quality.py       # Risk-of-bias assessment
├── synthesis.py     # Report generation
├── schemas.py       # Article, Extraction, Quality, Report schemas
├── prisma.py        # PRISMA flow diagram tracking
├── evaluation.py    # Precision/recall/F1/Cohen's kappa
└── pipeline.py      # End-to-end pipeline orchestrator
```

## Installation

```bash
pip install -e ".[dev]"
# For real LLM calls: pip install -e ".[llm]"
# For PubMed search: pip install -e ".[pubmed]"
```

## Quick Start

```python
from agentslr import AgentSLRPipeline, PipelineConfig, PathogenConfig

config = PipelineConfig(pathogen=PathogenConfig(name="ebola"))
pipeline = AgentSLRPipeline(config)  # Requires OPENAI_API_KEY
report = pipeline.run("What are the epidemiological parameters of Ebola?")
print(report.to_json())
```

### With Mock LLM (no API key needed)

```python
from agentslr import AgentSLRPipeline, PipelineConfig, PathogenConfig
from agentslr.harvest import create_mock_articles

pipeline = AgentSLRPipeline(
    PipelineConfig(pathogen=PathogenConfig(name="ebola")),
    mock_llm_fn=lambda p, s="": '{"decision":"include","reasoning":"ok","confidence":0.9}',
    mock_harvest_fn=lambda q, n: create_mock_articles("ebola", n),
)
report = pipeline.run()
```

## Testing

```bash
pytest tests/ -v  # 34 tests, all mocked (no API keys needed)
```

## Limitations

1. No real OCR capability for scanned PDFs
2. Mock mode only tests pipeline logic, not LLM quality
3. Cannot reproduce paper's 58x speedup metric
4. Screening quality depends entirely on LLM capability

## Citation

```bibtex
@misc{padarha2026agentslr,
    title={AgentSLR: Automating Systematic Literature Reviews in Epidemiology with Agentic AI},
    author={Shreyansh Padarha and Ryan Othniel Kearns and others},
    year={2026},
    eprint={2603.22327},
    archivePrefix={arXiv},
}
```

## License

MIT - Unofficial implementation.
