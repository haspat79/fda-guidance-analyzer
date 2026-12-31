import os
import requests
from pypdf import PdfReader

def extract_pdf_with_page_markers(pdf_path: str, max_pages: int = 35) -> dict:
    """Extracts text from an FDA guidance PDF with explicit [Page X] anchors for citation verification."""
    if not os.path.exists(pdf_path) or os.path.getsize(pdf_path) < 1000:
        return {"error": f"PDF missing or invalid at {pdf_path}"}

    try:
        reader = PdfReader(pdf_path)
        total_pages = len(reader.pages)
        extracted_chunks = []

        for idx in range(min(total_pages, max_pages)):
            text = reader.pages[idx].extract_text() or ""
            cleaned = " ".join(text.split())
            if cleaned:
                extracted_chunks.append(f"[Page {idx + 1}] {cleaned}")

        return {
            "source_file": os.path.basename(pdf_path),
            "total_pages_in_doc": total_pages,
            "pages_parsed": min(total_pages, max_pages),
            "full_text": "\n\n".join(extracted_chunks)
        }
    except Exception as e:
        return {"error": f"Failed to parse PDF: {str(e)}"}

def fetch_openfda_precedent(search_term: str = "bispecific", limit: int = 4) -> list[dict]:
    """Queries openFDA Drugs@FDA API for recent approved drug regulatory precedent."""
    url = "https://fda.gov"
    params = {"search": f'openfda.generic_name:"{search_term}" OR products.brand_name:"{search_term}"', "limit": limit}
    try:
        resp = requests.get(url, params=params, timeout=10)
        if resp.status_code != 200:
            return []
        results = resp.json().get("results", [])
        precedents = []
        for r in results:
            openfda = r.get("openfda", {})
            precedents.append({
                "application_number": r.get("application_number"),
                "sponsor": r.get("sponsor_name"),
                "brand_name": (openfda.get("brand_name") or ["N/A"])[0],
                "substance": (openfda.get("substance_name") or ["N/A"])[0]
            })
        return precedents
    except Exception:
        return []
