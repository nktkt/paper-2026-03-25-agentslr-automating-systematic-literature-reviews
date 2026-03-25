# Assumptions and Limitations

## Assumptions
1. LLM responses follow structured JSON schemas when prompted correctly
2. PubMed Entrez API is the primary article source (mock in tests)
3. Screening uses binary include/exclude decisions with reasoning
4. Data extraction schema covers: study metadata, population, outcomes, methodology
5. Quality assessment uses Newcastle-Ottawa Scale domains
6. The 9 pathogens are: Marburg, Ebola, Lassa, SARS, Zika, Nipah, RVF, CCHF, MERS

## Limitations
1. No real LLM API calls in tests (mock responses)
2. No PDF OCR implementation (paper uses Mistral OCR-3)
3. No PubMed API calls in tests
4. Cannot reproduce the paper's exact F1 scores without real LLM + data
5. Report quality depends entirely on LLM capability
6. No meta-analysis statistical computation
