from pdf_tool import extract_pdf_with_page_markers
from agent import RegulatoryImpactBrief, ComplianceGap, verify_page_citations

def run_evals():
    print("🧪 Running FDA Regulatory Guidance Analyzer Guardrail Evals...")

    # Test 1: PDF Extraction & Page Anchor Formatting
    pdf_res = extract_pdf_with_page_markers("docs/fda_guidance_sample.pdf", max_pages=5)
    assert "error" not in pdf_res and "[Page 1]" in pdf_res["full_text"], "PDF parsing or [Page 1] anchor failed"
    print(f"✅ Test 1 Passed: Extracted {pdf_res['pages_parsed']} pages with [Page X] citation anchors")

    # Test 2: Graceful Handling of Missing PDF
    missing_res = extract_pdf_with_page_markers("docs/non_existent.pdf")
    assert "error" in missing_res, "Expected graceful error dict for missing PDF"
    print("✅ Test 2 Passed: Missing PDF handled gracefully")

    # Test 3: Page-Bounds Citation Guardrail catches out-of-range page numbers
    mock_brief = RegulatoryImpactBrief(
        executive_summary="Test",
        gap_matrix=[
            ComplianceGap(
                gap_area="Potency Assay",
                severity="HIGH",
                internal_status="ELISA only",
                fda_expectation="Cell-based bioassay [Page 4]",
                action_owner="[AnalyticalDev]",
                recommended_action="Develop cell-based potency assay"
            )
        ],
        program_timeline_impacts=["Add 4 months for assay qualification"],
        cited_pages=[1, 4, 999]
    )
    bad_pages = verify_page_citations(mock_brief, pages_parsed=15)
    assert bad_pages == [999], f"Expected out-of-bounds page 999 flagged, got {bad_pages}"
    print("✅ Test 3 Passed: Page citation guardrail caught out-of-bounds page number (999)")

if __name__ == "__main__":
    run_evals()
