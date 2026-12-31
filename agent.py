import json
import re
import time
from datetime import datetime
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from pdf_tool import extract_pdf_with_page_markers, fetch_openfda_precedent

class ComplianceGap(BaseModel):
    gap_area: str = Field(description="Specific CMC, potency assay, comparability, or quality requirement.")
    severity: str = Field(description="HIGH, MEDIUM, or LOW regulatory inspection/clinical-hold risk.")
    internal_status: str = Field(description="What the internal CMC spec currently states.")
    fda_expectation: str = Field(description="What the FDA guidance requires, including exact [Page X] citation.")
    action_owner: str = Field(description="Functional lead: [CMC], [AnalyticalDev], [Regulatory], or [QA].")
    recommended_action: str = Field(description="Concrete deliverable to close the gap before IND/BLA.")

class RegulatoryImpactBrief(BaseModel):
    executive_summary: str = Field(description="Summary of regulatory alignment and critical clinical-hold or BLA filing risks.")
    gap_matrix: list[ComplianceGap] = Field(description="Structured list of compliance gaps between internal spec and FDA guidance.")
    program_timeline_impacts: list[str] = Field(description="Critical-path schedule or resource impacts for the Technical PM roadmap.")
    cited_pages: list[int] = Field(description="Exact integer page numbers cited in this brief (e.g., [1, 4, 12]).")

def verify_page_citations(brief: RegulatoryImpactBrief, pages_parsed: int) -> list[int]:
    """Deterministic Eval: Ensures every cited page number exists within the parsed PDF page range."""
    return [p for p in brief.cited_pages if p < 1 or p > pages_parsed]

def get_candidate_models(client) -> list[str]:
    candidates = ["gemini-3.5-flash-lite"]
    try:
        for m in client.models.list():
            name = m.name.replace("models/", "")
            if ("flash" in name or "gemma-3" in name) and "tts" not in name and "image" not in name and name not in candidates:
                candidates.append(name)
    except Exception:
        pass
    candidates.append("gemini-3.5-flash-lite")
    return candidates[:5]

def generate_with_fallback(client, prompt: str, system_instruction: str):
    last_error = None
    for model_name in get_candidate_models(client):
        try:
            print(f"🤖 Synthesizing regulatory gap analysis using {model_name}...")
            return client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    response_mime_type="application/json",
                    response_schema=RegulatoryImpactBrief,
                    temperature=0.1,
                ),
            )
        except Exception as e:
            print(f"⚠️ {model_name} unavailable ({type(e).__name__}), waiting 5s before fallback...")
            time.sleep(5)
            last_error = e
    raise last_error

def run_regulatory_analyzer(pdf_path: str = "docs/fda_guidance_sample.pdf", spec_path: str = "docs/internal_cmc_spec.md"):
    print(f"📄 Parsing FDA guidance PDF: {pdf_path}...")
    pdf_data = extract_pdf_with_page_markers(pdf_path, max_pages=35)
    if "error" in pdf_data:
        print(f"❌ Halted: {pdf_data['error']}")
        return

    with open(spec_path, "r", encoding="utf-8") as f:
        internal_spec = f.read()

    precedents = fetch_openfda_precedent("antibody", limit=3)

    client = genai.Client()
    system_instruction = (
        "You are a Principal Technical Program Manager in Biologics Regulatory Affairs & CMC. "
        "Compare the Internal Program Spec against the provided FDA Guidance PDF text. "
        "Every regulatory requirement MUST cite exact page anchors from the text (e.g., [Page 5]). "
        "Populate cited_pages with the exact integer page numbers referenced. Never invent page numbers."
    )

    prompt = (
        f"### INTERNAL CMC & PROGRAM SPECIFICATION\n{internal_spec}\n\n"
        f"### OPENFDA REGULATORY PRECEDENTS\n{json.dumps(precedents, indent=2)}\n\n"
        f"### FDA GUIDANCE DOCUMENT ({pdf_data['source_file']}, {pdf_data['pages_parsed']} pages parsed)\n"
        f"{pdf_data['full_text']}"
    )

    response = generate_with_fallback(client, prompt, system_instruction)
    brief = RegulatoryImpactBrief.model_validate_json(response.text)

    invalid_pages = verify_page_citations(brief, pdf_data["pages_parsed"])
    eval_status = (
        f"✅ PASSED (100% Valid Page Citations within Pages 1–{pdf_data['pages_parsed']})"
        if not invalid_pages else f"⚠️ WARNING: Out-of-bounds pages {invalid_pages}"
    )

    table_rows = [
        "| Gap Area | Severity | Owner | Internal Spec | FDA Guidance Expectation | Action Required |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |"
    ]
    for g in brief.gap_matrix:
        table_rows.append(
            f"| {g.gap_area} | **{g.severity}** | {g.action_owner} | {g.internal_status} | {g.fda_expectation} | {g.recommended_action} |"
        )

    date_str = datetime.now().strftime("%Y-%m-%d")
    md_output = f"""# FDA Regulatory & CMC Gap Analysis Brief
**Status:** DRAFT – REGULATORY & CMC REVIEW | **Date:** {date_str} | **Page Citation Eval:** {eval_status}

## 1. Executive Regulatory Alignment Summary
{brief.executive_summary}

## 2. Cross-Functional CMC & Regulatory Gap Matrix
{chr(10).join(table_rows)}

## 3. Critical-Path Program & Timeline Impacts
{chr(10).join(f"- {item}" for item in brief.program_timeline_impacts)}
"""

    filename = f"reports/{date_str}_FDA_CMC_gap_analysis.md"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(md_output)
    print(f"📄 Regulatory brief saved to {filename} | {eval_status}")

if __name__ == "__main__":
    run_regulatory_analyzer()
