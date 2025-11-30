import fitz  # PyMuPDF
import re
from uuid import uuid4
import csv
import requests
from io import BytesIO

SOURCE_URL = "https://www.midlandbankbd.net/wp-content/uploads/2024/12/SOC-SME-Banking_11-12-2024.pdf"

# 1. Download PDF and load it with fitz (PyMuPDF)
def load_pdf_from_url(url):
    response = requests.get(url)
    response.raise_for_status()
    pdf_bytes = BytesIO(response.content)
    return fitz.open(stream=pdf_bytes.read(), filetype="pdf")

# 1. Load text from file
def load_text_from_file(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()

# 2. Extract full text from PDF object
def extract_text_from_pdf(doc):
    full_text = ""
    for page in doc:
        full_text += page.get_text() + "\n\n"  # Separate pages by blank lines
    return full_text

# 3. Define header patterns for chunk splitting (adjust as needed)
HEADER_PATTERNS = [
    r"^Account Maintenance Fees",
    r"^Loan Processing fee",
    r"^Loan Application fee",
    r"^Loan Against all Schemes",
    r"^Loan Processing/ Reschedule/Restructure Fee",
    r"^Loans and advances unsecured",
    r"^Cheque Dishonoring Charge",
    r"^Miscellaneous Fees /Charges/Commission",
    r"^Documentation Charges",
    r"^L/C Commission Fee",
    r"^Early Settlement Fee",
    r"^Partial Settlement Fee",
    r"^Stamp Charge",
    r"^CIB Charge",
    r"^Legal Charge",
    r"^Valuation Charge",
    r"^Others \( not specified above\)",
]

HEADER_REGEX = re.compile("|".join(HEADER_PATTERNS), re.IGNORECASE)

# 4. Split raw text into chunks by headers
def chunk_pdf_text(raw_text):
    chunks = []
    current_section = None
    current_chunk_lines = []

    for line in raw_text.splitlines():
        line = line.strip()
        if not line:
            continue

        if HEADER_REGEX.match(line):
            if current_chunk_lines:
                chunks.append({
                    "chunk_id": str(uuid4()),
                    "chunk_text": "\n".join(current_chunk_lines).strip(),
                    "section": current_section or "general"
                })
                current_chunk_lines = []

            current_section = line
        else:
            current_chunk_lines.append(line)

    if current_chunk_lines:
        chunks.append({
            "chunk_text": "\n".join(current_chunk_lines).strip(),
            "section": current_section or "general"
        })

    return chunks

# 5. Enrich chunks with product_name and category based on section headers
def enrich_chunks(chunks):
    enriched = []

    for chunk in chunks:
        section = chunk["section"] or "general"
        text = chunk["chunk_text"]
        

        # Set default product and category
        product_name = "SME Banking"
        category = "loan"

        section_lower = section.lower()

        # Match by keywords
        if "account maintenance" in section_lower:
            category = "account_maintenance"
        elif "loan processing" in section_lower:
            category = "loan_processing"
        elif "loan application" in section_lower:
            category = "loan_application"
        elif "reschedule" in section_lower:
            category = "loan_reschedule"
        elif "collateral" in section_lower:
            category = "loan_unsecured"
        elif "cheque dishonoring" in section_lower:
            category = "cheque_dishonor"
        elif "miscellaneous" in section_lower:
            category = "miscellaneous"
        elif "documentation" in section_lower:
            category = "documentation"
        elif "l/c commission" in section_lower:
            category = "lc_commission"
        elif "early settlement" in section_lower:
            category = "early_settlement"
        elif "partial settlement" in section_lower:
            category = "partial_settlement"
        elif "stamp charge" in section_lower:
            category = "stamp"
        elif "cib charge" in section_lower:
            category = "cib"
        elif "legal charge" in section_lower:
            category = "legal"
        elif "valuation charge" in section_lower:
            category = "valuation"
        elif "others" in section_lower:
            category = "others"
        else:
            category = "general"


        enriched.append({
            "charge_type": category,
            "chunk_text": text,
            "source": SOURCE_URL,
            "product_name": product_name,
            "category": category,
            "section": section
        })

    return enriched


# 6. Export enriched chunks to CSV
import csv

def export_to_csv(payloads, filename="corporate_chunks_preview.csv"):
    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=[
            "charge_type", "section", "category", "product_name", "source", "chunk_text"
        ])
        writer.writeheader()
        for p in payloads:
            writer.writerow({
                "charge_type": p["charge_type"],
                "section": p["section"],
                "category": p["category"],
                "product_name": p["product_name"],
                "source": p["source"],
                "chunk_text": p["chunk_text"]
            })
    print(f"✅ Exported {len(payloads)} chunks to {filename} without chunk IDs.")


# === Main workflow ===
if __name__ == "__main__":
    print("⏳ Downloading PDF and loading...")
    pdf_doc = load_pdf_from_url(SOURCE_URL)
    print("✅ PDF loaded.")

    raw_text = extract_text_from_pdf(pdf_doc)
    print("✅ Extracted raw text from PDF.")


    chunks = chunk_pdf_text(raw_text)
    print(f"✅ Split raw text into {len(chunks)} chunks based on headers.")

    enriched_chunks = enrich_chunks(chunks)
    print("✅ Enriched chunks with product and category metadata.")

    export_to_csv(enriched_chunks)
