# FDA Regulatory Guidance & CMC Impact Analyzer

An automated long-context AI agent built for Technical Product & Program Managers in Biologics, CMC, and Regulatory Affairs. Ingests multi-page **FDA Guidance PDFs** alongside internal CMC/clinical specifications, maps compliance gaps across functional owners (`[CMC]`, `[AnalyticalDev]`, `[Regulatory]`, `[QA]`), and enforces page-anchored citation verification.

## Key Engineering & TPM Features
1. **Page-Anchored Long-Context PDF Parsing (`pdf_tool.py`):** Extracts multi-page FDA guidance documents with explicit `[Page X]` markers and enriches context with **openFDA Drugs@FDA** regulatory precedents.
2. **Cross-Document Gap Matrix (`agent.py`):** Uses Gemini's large context window and Pydantic structured outputs to compare internal program specs against FDA expectations without fragile RAG chunking.
3. **Page-Bounds Citation Eval Guardrail (`eval.py`):** Deterministically verifies that every cited page number exists within the parsed PDF document bounds before saving (`✅ PASSED`).
