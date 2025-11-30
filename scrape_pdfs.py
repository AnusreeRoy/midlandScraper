# import os, re, hashlib, requests
# from datetime import datetime
# from pathlib import Path
# from bs4 import BeautifulSoup
# import fitz  # PyMuPDF
# import chromadb
# from chromadb.utils import embedding_functions


# client = chromadb.PersistentClient(path="./chroma_rich")
# embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="BAAI/bge-base-en-v1.5")
# collection = client.get_or_create_collection(name="midland_detailed", embedding_function=embedding_func)

import requests
import fitz  # PyMuPDF

# def fetch_pdf_text_from_url(url):
#     res = requests.get(url, timeout=10)
#     res.raise_for_status()
#     pdf_bytes = res.content

#     doc = fitz.open(stream=pdf_bytes, filetype="pdf")
#     full_text = ""
#     for page in doc:
#         full_text += page.get_text()
#     return full_text


# def extract_product_blocks(text):
#     # Split by product headers
#     product_headers = re.findall(r"MDB\s+[A-Z][A-Za-z\s]+", text)
#     blocks = {}
#     for header in product_headers:
#         pattern = rf"{re.escape(header)}(.*?)(?=MDB\s+[A-Z][A-Za-z\s]+|Retail Loan|$)"
#         match = re.search(pattern, text, re.DOTALL)
#         if match:
#             blocks[header.strip()] = match.group(1).strip()
#     return blocks

# def infer_charge_types(text):
#     types = []
#     if "maintenance" in text.lower():
#         types.append("Account Maintenance")
#     if "closure" in text.lower():
#         types.append("A/C Closure")
#     if "cheque" in text.lower():
#         types.append("Cheque Book")
#     if "statement" in text.lower():
#         types.append("Account Statement")
#     if "transfer" in text.lower():
#         types.append("Account Transfer")
#     if "excise duty" in text.lower():
#         types.append("Excise Duty")
#     if "vat" in text.lower():
#         types.append("VAT")
#     if "processing fee" in text.lower():
#         types.append("Processing Fee")
#     if "early settlement" in text.lower():
#         types.append("Early Settlement")
#     if "penal interest" in text.lower():
#         types.append("Penal Interest")
#     if "reschedule" in text.lower():
#         types.append("Reschedule Fee")
#     return types


# def store_charge_chunks(raw_text, source="SOC-General-Banking_2025.txt"):
#     blocks = extract_product_blocks(raw_text)
#     effective_date = "2025-08-10"

#     for i, (product_name, chunk_text) in enumerate(blocks.items()):
#         charge_types = infer_charge_types(chunk_text)
#         doc_id = hashlib.sha256(f"{source}_{product_name}_{i}".encode()).hexdigest()

#         metadata = {
#             "source": source,
#             "title": "General Banking Charges",
#             "product_name": product_name,
#             "category": "charges",
#             "chunk_type": "charge",
#             "charge_type": ", ".join(charge_types),
#             "effective_date": effective_date,
#             "chunk_index": i,
#             "scraped_at": datetime.now().isoformat()
#         }

#         collection.add(
#             ids=[doc_id],
#             documents=[chunk_text],
#             metadatas=[metadata]
#         )

#     print(f"✅ Stored {len(blocks)} product-level charge chunks from {source}")
    
    
# pdf_url = "https://www.midlandbankbd.net/wp-content/uploads/2025/08/SOC-General-Banking_2025.pdf"
# raw_text = fetch_pdf_text_from_url(pdf_url)
# store_charge_chunks(raw_text, source=pdf_url)


# migration_charge_chunks.py

# import fitz
# import re
# import hashlib
# from datetime import datetime
# from chromadb import Client  # or your existing ChromaDB client setup

# # ✅ CONFIG
# PDF_URL = "https://www.midlandbankbd.net/wp-content/uploads/2025/08/SOC-General-Banking_2025.pdf"
# COLLECTION_NAME = "midland_detailed"
# EFFECTIVE_DATE = "2025-08-10"
# VERSION_TAG = "v2"
# SOURCE_NAME = "SOC-General-Banking_2025.pdf"

# PRODUCT_ALIASES = {
#     "MDB Super Saver": "MDB Super Saver",
#     "MDB College Saver": "MDB College Saver",
#     "MDB School Saver": "MDB School Saver",
#     "MDB RMG Star": "MDB RMG Star",
#     "MDB SND Account": "MDB SND Account",
#     "MDB Current Account": "MDB Current Account",
#     "MDB Personal Retail A/C": "MDB Current Account",
#     "MDB Abiram": "MDB Abiram",
#     "MDB Savings Account": "MDB Savings Account",
    
# }

# CHARGE_KEYWORDS = [
#     "maintenance", "closure", "cheque", "statement", "transfer",
#     "excise duty", "vat", "processing fee", "early settlement",
#     "penal interest", "reschedule", "sms alert", "npsb-ibft", "certificate of tax",
# ]

# # ✅ UTILS
# def fetch_pdf_blocks(url):
#     res = requests.get(url, timeout=10)
#     res.raise_for_status()
#     pdf_bytes = res.content
#     doc = fitz.open(stream=pdf_bytes, filetype="pdf")
#     blocks = []
#     for page in doc:
#         blocks.extend(page.get_text("blocks"))
#     return blocks

# def normalize_spacing(text):
#     return re.sub(r'\n(?=\w)', ' ', text)

# def infer_charge_types(text):
#     types = []
#     text_lower = text.lower()
#     for kw in CHARGE_KEYWORDS:
#         if kw in text_lower:
#             types.append(kw.title().replace("_", " "))
#     return types

# def group_blocks_by_product(blocks):
#     grouped = {}
#     current_product = None
#     for _, _, _, _, text, *_ in blocks:
#         text = normalize_spacing(text.strip())
#         if re.match(r"MDB\s+[A-Z][A-Za-z\s/]+", text):
#             current_product = PRODUCT_ALIASES.get(text.strip(), text.strip())
#             grouped[current_product] = []
#         elif current_product:
#             grouped[current_product].append(text)
#     return grouped

# def store_chunks(grouped_blocks, collection):
#     count = 0
#     for i, (product_name, lines) in enumerate(grouped_blocks.items()):
#         chunk_text = "\n".join(lines)
#         charge_types = infer_charge_types(chunk_text)
#         doc_id = hashlib.sha256(f"{SOURCE_NAME}_{product_name}_{i}".encode()).hexdigest()

#         metadata = {
#             "source": SOURCE_NAME,
#             "title": "General Banking Charges",
#             "product_name": product_name,
#             "category": "charges",
#             "chunk_type": "charge",
#             "charge_type": ", ".join(charge_types),
#             "effective_date": EFFECTIVE_DATE,
#             "chunk_index": i,
#             "scraped_at": datetime.now().isoformat(),
#             "version": VERSION_TAG
#         }

#         collection.add(
#             ids=[doc_id],
#             documents=[chunk_text],
#             metadatas=[metadata]
#         )
#         count += 1

#     print(f"✅ Stored {count} enriched charge chunks with product names.")

# # ✅ MAIN
# def run_migration():
#     print("🚀 Starting migration...")
#     blocks = fetch_pdf_blocks(PDF_URL)
#     grouped = group_blocks_by_product(blocks)

#     client = Client()
#     collection = client.get_or_create_collection(COLLECTION_NAME)

#     store_chunks(grouped, collection)
#     print("✅ Migration complete.")

# if __name__ == "__main__":
#     run_migration()

#__________________________________________________________________________________________________________________________

# import fitz  # PyMuPDF
# import re
# from uuid import uuid4
# import csv

# PDF_PATH = r"C:\Users\mdbl.plc\Downloads\SOC-General-Banking_2025.pdf"
# SOURCE_URL = "https://www.midlandbankbd.net/wp-content/uploads/2025/08/SOC-General-Banking_2025.pdf"

# # 1. Extract full text from PDF
# def extract_text_from_pdf(pdf_path):
#     doc = fitz.open(pdf_path)
#     full_text = ""
#     for page in doc:
#         full_text += page.get_text() + "\n\n"  # Separate pages by blank lines
#     return full_text

# # 2. Define header patterns for chunk splitting
# HEADER_PATTERNS = [
#     r"^MDB [^\n]+",  # Products starting with "MDB "
#     r"^GENERAL BANKING",
#     r"^LOCKER CHARGES",
#     r"^ITEM CHARGES",
#     r"^Certificate Related Fees & Charges",
#     r"^Cheque and Cheque Book related fees & Charges",
#     r"^Remittance.*",
#     r"^MDB PERSONAL LOAN"
# ]
# HEADER_REGEX = re.compile("|".join(HEADER_PATTERNS), re.IGNORECASE)

# # 3. Split raw text into chunks by headers
# def chunk_pdf_text(raw_text):
#     chunks = []
#     current_section = None
#     current_chunk_lines = []

#     for line in raw_text.splitlines():
#         line = line.strip()
#         if not line:
#             continue

#         if HEADER_REGEX.match(line):
#             # If there's existing chunk lines, save previous chunk first
#             if current_chunk_lines:
#                 chunks.append({
#                     "chunk_id": str(uuid4()),
#                     "chunk_text": "\n".join(current_chunk_lines).strip(),
#                     "section": current_section or "general"
#                 })
#                 current_chunk_lines = []

#             current_section = line  # Update current section to the header
#         else:
#             current_chunk_lines.append(line)

#     # Add last chunk if any
#     if current_chunk_lines:
#         chunks.append({
#             "chunk_id": str(uuid4()),
#             "chunk_text": "\n".join(current_chunk_lines).strip(),
#             "section": current_section or "general"
#         })

#     return chunks

# # 4. Enrich chunks with product_name and category based on section headers
# def enrich_chunks(chunks):
#     enriched = []

#     for chunk in chunks:
#         section = chunk["section"].lower() if chunk["section"] else ""
#         text = chunk["chunk_text"]
#         chunk_id = chunk["chunk_id"]

#         product_name = ""
#         category = "general"

#         # Map section patterns to products and categories
#         if "savings account" in section or "super saver" in section or "college saver" in section:
#             product_name = "MDB Savings Account"
#             category = "savings_account"
#         elif "personal loan" in section:
#             product_name = "MDB Personal Loan"
#             category = "loan"
#         elif "locker charges" in section:
#             category = "locker"
#         elif "cheque" in section:
#             category = "cheque_book"
#         elif "remittance" in section:
#             category = "remittance"
#         elif "snd" in section:
#             product_name = "MDB SND Account"
#             category = "current_account"
#         elif "current account" in section:
#             product_name = "MDB Current Account"
#             category = "current_account"
#         elif "rmg star" in section:
#             product_name = "MDB RMG Star"
#             category = "savings_account"
#         elif "abiram" in section:
#             product_name = "MDB Abiram Account"
#             category = "current_account"


#         enriched.append({
#             "chunk_id": chunk_id,
#             "chunk_text": text,
#             "source": SOURCE_URL,
#             "product_name": product_name,
#             "category": category,
#             "section": chunk["section"] or "general"
#         })

#     return enriched

# # 5. Export enriched chunks to CSV for inspection or batch ingestion
# def export_chunks_to_csv(enriched_chunks, output_file="cleaned_soc_chunks.csv"):
#     with open(output_file, "w", newline='', encoding="utf-8") as f:
#         writer = csv.DictWriter(f, fieldnames=[
#             "chunk_id", "chunk_text", "source", "product_name", "category", "section"
#         ])
#         writer.writeheader()
#         writer.writerows(enriched_chunks)

#     print(f"✅ Exported {len(enriched_chunks)} enriched chunks to {output_file}")

# # === Main workflow ===
# if __name__ == "__main__":
#     raw_text = extract_text_from_pdf(PDF_PATH)
#     print("✅ Extracted raw text from PDF.")

#     chunks = chunk_pdf_text(raw_text)
#     print(f"✅ Split raw text into {len(chunks)} chunks based on headers.")

#     enriched_chunks = enrich_chunks(chunks)
#     print("✅ Enriched chunks with product and category metadata.")

#     export_chunks_to_csv(enriched_chunks)


import csv
from chromadb import PersistentClient
from chromadb.utils import embedding_functions

# Set up ChromaDB and embedding model
client = PersistentClient(path="./chroma_rich")
embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="BAAI/bge-base-en-v1.5"
)
collection = client.get_or_create_collection(
    name="midland_detailed",
    embedding_function=embedding_func
)

# Load and validate chunks from CSV
def load_chunks_from_csv(file_path):
    with open(file_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        chunks = list(reader)
    return chunks

def clean_chunks(chunks):
    seen_ids = set()
    cleaned = []
    for chunk in chunks:
        # Skip if text is missing or ID is duplicated
        if not chunk["chunk_text"].strip():
            print(f"⚠️ Skipping empty chunk: {chunk['chunk_id']}")
            continue
        if chunk["chunk_id"] in seen_ids:
            print(f"⚠️ Skipping duplicate chunk ID: {chunk['chunk_id']}")
            continue
        seen_ids.add(chunk["chunk_id"])
        cleaned.append(chunk)
    return cleaned

chunks = load_chunks_from_csv("SME_charges.csv")
chunks = clean_chunks(chunks)

# Ingest into ChromaDB
documents = [chunk["chunk_text"] for chunk in chunks]
metadatas = [
    {
        "source": chunk["source"],
        "product_name": chunk["product_name"],
        "category": chunk["category"],
        "section": chunk["section"]
    }
    for chunk in chunks
]
ids = [chunk["chunk_id"] for chunk in chunks]

collection.add(
    documents=documents,
    metadatas=metadatas,
    ids=ids
)

print(f"✅ Inserted {len(chunks)} chunks into ChromaDB using embedded model.")

# results = collection.query(
#     query_texts=["What is the account closure fee for College Saver account?"],
#     n_results=3
# )

# for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
#     print("🔍 Result:")
#     print(doc)
#     print("📌 Metadata:", meta)
#     print("---")
