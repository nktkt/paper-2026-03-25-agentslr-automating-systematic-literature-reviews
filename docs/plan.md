# Implementation Plan: AgentSLR

## Summary
AgentSLR automates systematic literature reviews in epidemiology using agentic AI.
The pipeline covers: article retrieval, screening (title/abstract + full-text),
data extraction, quality assessment, and report synthesis. Tested on 9 WHO-priority
pathogens, achieves 58x speedup (7 weeks -> 20 hours) with human-comparable quality.

## MVP Scope

### Included
1. **Pipeline orchestrator** - PRISMA-compliant multi-stage workflow
2. **Harvest agent** - PubMed search via Entrez API (or mock)
3. **Screening agent** - Title/abstract + full-text screening with I/E criteria
4. **Extraction agent** - Structured data extraction (parameters, models, outbreaks)
5. **Quality assessment agent** - Risk-of-bias via Newcastle-Ottawa / Cochrane
6. **Synthesis agent** - Report generation from extracted data
7. **LLM interface** - OpenAI-compatible (real or mock for testing)
8. **Schemas** - Epidemiological data extraction schemas
9. **PRISMA tracker** - Flow diagram data collection
10. **Evaluation** - Precision/recall/F1 against ground truth
11. **9 pathogen configs** - Marburg, Ebola, Lassa, SARS, Zika, Nipah, RVF, CCHF, MERS

### Non-goals
- Real PubMed API calls in tests (uses mock)
- PDF OCR (references Mistral OCR-3 but not implemented)
- Full 300+ article processing
- Meta-analytic pooled estimates
- Actual LLM API key usage in tests

## Architecture
```
User Prompt (pathogen + research question)
    |
    v
[Harvest Agent] -> PubMed search -> article metadata
    |
    v
[Screening Agent] -> title/abstract -> full-text -> included articles
    |
    v
[Extraction Agent] -> parameters, models, outbreaks -> structured data
    |
    v
[Quality Agent] -> risk-of-bias assessment per study
    |
    v
[Synthesis Agent] -> narrative synthesis -> PRISMA report
```

## File Plan
| File | Purpose |
|------|---------|
| `agentslr/config.py` | Pathogen configs, LLM settings, I/E criteria |
| `agentslr/agents.py` | Base agent, LLM client interface (real + mock) |
| `agentslr/harvest.py` | Article retrieval from PubMed |
| `agentslr/screening.py` | Title/abstract + full-text screening |
| `agentslr/extraction.py` | Structured epidemiological data extraction |
| `agentslr/quality.py` | Risk-of-bias / quality assessment |
| `agentslr/synthesis.py` | Report generation |
| `agentslr/schemas.py` | Data schemas (study, extraction, assessment) |
| `agentslr/prisma.py` | PRISMA flow tracking |
| `agentslr/evaluation.py` | Evaluation metrics |
| `agentslr/pipeline.py` | End-to-end pipeline orchestrator |

## Test Plan
1. Schemas: validation, serialization
2. Screening: include/exclude logic, criteria matching
3. Extraction: field parsing, structured output
4. Quality: risk-of-bias scoring
5. PRISMA: flow diagram counts
6. Evaluation: precision/recall/F1
7. Pipeline: end-to-end with mock LLM
