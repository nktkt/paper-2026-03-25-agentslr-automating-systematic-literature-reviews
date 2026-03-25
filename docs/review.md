# Code Review

## Tests: 34/34 passed (0 failures, first run)
- schemas: 9 tests
- screening: 5 tests (include, exclude, batch, malformed, fulltext)
- extraction: 3 tests
- evaluation: 9 tests (precision/recall/F1, kappa, extraction F1)
- prisma: 5 tests
- pipeline: 3 tests (full run, prisma flow, report JSON)

## Verified
- [x] All agents use mock LLM in tests
- [x] Malformed JSON responses handled gracefully (safe default: exclude)
- [x] PRISMA counts are consistent through pipeline
- [x] No API keys committed
- [x] All 9 pathogens configurable
