# PRD: FDA Regulatory Guidance & CMC Impact Analyzer

| Metadata | Details |
| :--- | :--- |
| **Document Owner** | Hasmukh Patel, Technical Product / Program Manager |
| **Stakeholders** | CMC / Process Development, Analytical Development, Regulatory Affairs, Quality Assurance |
| **Stack** | Gemini Flash-Lite (Long Context) + Python (`pypdf`) + openFDA API + GitHub Actions |

## 1. Problem Statement
When the FDA issues new or revised biologics/CMC guidance (often 30–100 pages), Regulatory Affairs and CMC leads spend days manually cross-referencing requirements against internal IND/BLA specifications. Missed expectations—such as potency assay bioactivity requirements or bioreactor scale-up comparability protocols—are a leading cause of FDA clinical holds and Complete Response Letters (CRLs).

## 2. Architectural Choice: Long-Context vs. RAG
Rather than splitting FDA guidance PDFs into arbitrary vector chunks (which frequently severs regulatory exceptions from the main requirement), this agent leverages Gemini's large context window with explicit `[Page X]` markers so the model reasons over the entire regulatory document holistically.

## 3. Functional & Evaluation Requirements (Evals)
* **FR-1 (Page-Anchored Traceability):** Every gap in the output matrix must cite a verifiable `[Page X]` from the source PDF.
* **FR-2 (Out-of-Bounds Page Guardrail):** `verify_page_citations()` rejects any cited page index outside `[1, pages_parsed]`.
* **FR-3 (HITL Governance):** Outputs are tagged `DRAFT – REGULATORY & CMC REVIEW` and require Regulatory Affairs sign-off prior to formal IND/BLA submission updates.
