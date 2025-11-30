from chromadb import PersistentClient
import json

# Connect to your ChromaDB
client = PersistentClient(path="./chroma_rich")
collection = client.get_collection("midland_detailed")

# def infer_islamic_subcategory(text: str) -> str:
#     text = text.lower()
#     if any(k in text for k in ["loan", "finance", "bai muajjal", "shirkatul melk"]):
#         return "loan"
#     elif any(k in text for k in ["deposit", "savings", "term deposit", "dps", "double benefit", "hajj"]):
#         return "savings"
#     elif any(k in text for k in ["current account", "abiram", "payroll", "personal retail"]):
#         return "current"
#     return "general"
    

# def update_islamic_subcategories(collection, backup_path="islamic_backup.json"):
#     print("🔍 Fetching Islamic chunks...")
#     data = collection.get(
#         where={"category": "islamic"},
#         include=["documents", "metadatas"]
#     )

#     updated = []
#     backup = []

#     for doc, meta, chunk_id in zip(data["documents"], data["metadatas"], data["ids"]):
#         old_meta = dict(meta)
#         subcat = infer_islamic_subcategory(doc)

#         # Skip if already tagged correctly
#         if meta.get("subcategory") == subcat:
#             continue

#         new_meta = dict(meta)
#         new_meta["subcategory"] = subcat

#         updated.append({
#             "id": chunk_id,
#             "document": doc,
#             "metadata": new_meta
#         })
#         backup.append({
#             "id": chunk_id,
#             "document": doc,
#             "metadata": old_meta
#         })

#     # 🛡️ Backup original metadata
#     if backup:
#         with open(backup_path, "w", encoding="utf-8") as f:
#             json.dump(backup, f, indent=2)
#         print(f"🛡️ Backup saved to {backup_path}")

#     # ✅ Update chunks
#     for chunk in updated:
#         collection.update(
#             ids=[chunk["id"]],
#             documents=[chunk["document"]],
#             metadatas=[chunk["metadata"]]
#         )
#         print(f"🔄 Updated chunk ID {chunk['id']} with subcategory '{chunk['metadata']['subcategory']}'")

#     print(f"✅ Updated {len(updated)} Islamic chunks with subcategories.")



# # Define SME product names
# SME_PRODUCTS = {
#     "MDB Green Loan", "MDB IT Uddog", "MDB Krishi Loan", "MDB Nari Uddog", "MDB Praromvik",
#     "MDB Orjon", "MDB Ogroj", "MDB Diptimoyi(WE)", "MDB Nirbhorota", "MDB Start-up", "MDB Nirman"
# }

# def normalize(text):
#     return text.lower().strip()

# def tag_sme_chunks(collection):
#     all_docs = collection.get(include=["documents", "metadatas"])
#     updates = []

#     for doc_id, doc_text, metadata in zip(all_docs["ids"], all_docs["documents"], all_docs["metadatas"]):
#         section = normalize(metadata.get("section", ""))
#         title = normalize(metadata.get("title", ""))
#         doc_text_lower = normalize(doc_text)

#         for product in SME_PRODUCTS:
#             product_lower = normalize(product)
#             if product_lower in section or product_lower in doc_text_lower:
#                 # ✅ Revert category to "Loan" and tag SME as sub_category
#                 metadata["category"] = "Loan"
#                 metadata["sub_category"] = "SME"
#                 updates.append((doc_id, doc_text, metadata))
#                 break  # No need to check other products

#     print(f"✅ Updating {len(updates)} chunks to category='Loan' with sub_category='SME'...")
#     for doc_id, doc_text, metadata in updates:
#         collection.update(ids=[doc_id], documents=[doc_text], metadatas=[metadata])


# def audit_sme_chunks(collection, limit=10):
#     sme_docs = collection.get(where={"sub_category": "SME"}, include=["metadatas", "documents"])
#     print(f"\n🧪 Auditing {len(sme_docs['documents'])} SME-tagged chunks:\n")
#     for meta, doc in zip(sme_docs["metadatas"], sme_docs["documents"][:limit]):
#         print(f"📌 Category: {meta.get('category', 'N/A')} | Sub: {meta.get('sub_category', 'N/A')} | Title: {meta.get('title', 'N/A')}")
#         print(f"✂️ Snippet:\n{doc[:150]}...\n")


# def export_sme_chunks(collection, filepath="sme_chunks.json"):
#     sme_docs = collection.get(where={"sub_category": "SME"}, include=["metadatas", "documents", "ids"])
#     export_data = [
#         {"id": doc_id, "metadata": meta, "document": doc}
#         for doc_id, meta, doc in zip(sme_docs["ids"], sme_docs["metadatas"], sme_docs["documents"])
#     ]
#     with open(filepath, "w", encoding="utf-8") as f:
#         json.dump(export_data, f, ensure_ascii=False, indent=2)
#     print(f"📤 Exported {len(export_data)} SME chunks to {filepath}")


# # 🔁 Main entry point
# def process_sme_metadata(collection, export=False):
#     tag_sme_chunks(collection)
#     audit_sme_chunks(collection)
#     if export:
#         export_sme_chunks(collection)

# # Example usage:
# # from chromadb import Client
# # client = Client()
# # collection = client.get_collection("your_collection_name")
# process_sme_metadata(collection, export=True)




# if __name__ == "__main__":
#     update_islamic_subcategories(collection)


# from datetime import datetime

# WOMEN_PRODUCTS = {
#     "mdb sathi",
#     "nari uddog",
#     "diptimoye",
#     "saalam sathi",
# }

# def normalize(text):
#     return text.lower().strip()

# def tag_women_banking_chunks(collection):
#     all_docs = collection.get(include=["documents", "metadatas"])
#     updates = []

#     for doc_id, doc_text, metadata in zip(
#         all_docs["ids"], all_docs["documents"], all_docs["metadatas"]
#     ):
#         title = normalize(metadata.get("title", ""))
#         section = normalize(metadata.get("section", ""))
#         text = normalize(doc_text)

#         # Check if any of our women products appear in title/section/text
#         if any(prod in title or prod in section or prod in text for prod in WOMEN_PRODUCTS):
#             metadata["audience_segment"] = "women_banking"
#             metadata["tagged_at"] = datetime.utcnow().isoformat()
#             updates.append((doc_id, metadata))

#     print(f"✅ Updating {len(updates)} chunks with audience_segment='women_banking'...")

#     # Bulk‐update in batches for safety
#     batch_size = 500
#     for i in range(0, len(updates), batch_size):
#         batch = updates[i : i + batch_size]
#         ids_batch, metas_batch = zip(*batch)
#         collection.update(ids=list(ids_batch), metadatas=list(metas_batch))

# def audit_women_banking_chunks(collection, limit=10):
#     docs = collection.get(
#         where={"audience_segment": "women_banking"},
#         include=["metadatas", "documents"]
#     )
#     print(f"\n🧪 Auditing {len(docs['documents'])} women_banking chunks:\n")
#     for meta, doc in zip(docs["metadatas"][:limit], docs["documents"][:limit]):
#         print(f"📌 Title: {meta.get('title')} | Section: {meta.get('section')}")
#         print(f"✂️ Snippet:\n{doc[:150]}...\n")

# def export_women_banking_chunks(collection, filepath="women_banking_chunks.json"):
#     docs = collection.get(
#         where={"audience_segment": "women_banking"},
#         include=["ids", "metadatas", "documents"]
#     )
#     data = [
#         {"id": id_, "metadata": m, "document": d}
#         for id_, m, d in zip(docs["ids"], docs["metadatas"], docs["documents"])
#     ]
#     with open(filepath, "w", encoding="utf-8") as f:
#         json.dump(data, f, ensure_ascii=False, indent=2)
#     print(f"📤 Exported {len(data)} chunks to {filepath}")


# def process_women_metadata(collection, export=False):
#     tag_women_banking_chunks(collection)
#     audit_women_banking_chunks(collection)
#     if export:
#         export_women_banking_chunks(collection)
        
        
# process_women_metadata(collection, export=True)

# 1. Fetch all IDs + metadatas
# results = collection.get(include=["documents", "metadatas"])

# # 2. Print out any tagged chunks in the suspect sections
# for cid, meta in zip(results["ids"], results["metadatas"]):
#     if meta.get("section") in {"General", "MDB PERSONAL RETAIL ACCOUNT"}:
#         print(f"{cid}: audience_segment = {meta.get('audience_segment')}")
#         print(f"Snippet: {results['documents'][results['ids'].index(cid)][:150]}...\n")

# results = collection.query(
#     query_texts=["Corporate Banking Division Charges"],
#     where={"category": "Corporate Banking Division (Credit Operations)"},
#     n_results=10  # You can adjust this number
# )

# # Print each result
# for i, doc in enumerate(results["documents"][0]):
#     print(f"\n🔹 Result {i+1}")
#     print(f"📄 ID: {results['ids'][0][i]}")
#     print(f"📦 Metadata: {results['metadatas'][0][i]}")
#     print(f"📝 Text:\n{doc[:500]}...")  # Print first 500 characters


import re
import csv
import uuid
from chromadb import PersistentClient
from chromadb.utils import embedding_functions

# Step 1: Paste extracted content from the PDF
raw_text = """
Corporate Banking Division (Credit Operations)
SCHEDULE OF CHARGES
Items
Charges
Account Maintenance Fees
All loan accounts fee:
No account maintenance fee for loans accounts including OD/CC/(Hypo) account
Loan Management Fees
Loan Against all Schemes/FDR/Share/all other Securities (MDB)
Loan Against all Schemes/FDR/Share/all other Securities (other Bank/FI)
Loans and advances unsecured or partially secured by any type of collateral
Nil
Nil
Nil
Management fee for loan related services like
Nil
time extension, collateral rearrangement, release, renewal/rescheduling/restructuring, revision of covenants/condition, interest rate, and other loan related services.
Miscellaneous Fees /Charges/Commission
Upfront fees
Commitment Fee
Early Settlement Fee
Partial Settlement Fee
Price of Loan Application Form(s)
CIB Charge
Project Counselling and Feasibility Studies
Corporate Restructuring
Loan Syndication
Arrangement of Foreign Currency Loans
Facility & Security Agency Services
Nil
Nil
As per negotiation on the basis of customer-banker relationship; maximum up to 2% on loan amount.
As per negotiation on the basis of customer-banker relationship; maximum up to of 2% on partially settled amount.
No charge is applicable
As per Bangladesh Bank Guideline
as per negotiation
as per negotiation
as per negotiation
as per negotiation
as per negotiation
SCHEDULE OF CHARGES ** VAT to be deducted on standard declared charges & fees although Bank may reduce the charges & fees customer to customer.
*** Note: Pricing for Syndication loan will be guided by respective Information memorandum (IM) Updated on 06.04.2024
"""

# Step 2: Chunk and enrich
def chunk_and_enrich(text):
    fee_chunks = re.split(r"\n(?=[A-Z].*?:|Upfront fees|Commitment Fee|Early Settlement Fee|Partial Settlement Fee|CIB Charge)", text)
    fee_chunks = [chunk.strip() for chunk in fee_chunks if len(chunk.strip()) > 30]

    def infer_charge_type(chunk):
        match = re.search(r"^(.*?Fee|Charge|Commission)", chunk)
        return match.group(1).strip() if match else "General Fee"

    def build_chunk_payload(text, index):
        charge_type = infer_charge_type(text)
        return {
            "chunk_id": f"corp_chunk_{index}_{uuid.uuid4().hex[:6]}",
            "chunk_text": "CORPORATE_BANKING_PRIORITY " * 3 + "Schedule of Charges for Corporate Banking Division: " + text,
            "source": "https://www.midlandbankbd.net/wp-content/uploads/2024/12/MDB_Schedule_of_Charges_for_CBD_CreditOperation_2024.pdf",
            "product_name": "Corporate Loans",
            "category": "Corporate Banking Division (Credit Operations)",
            "section": "Loan Management Fees",
            "charge_type": charge_type
        }

    return [build_chunk_payload(text, i) for i, text in enumerate(fee_chunks)]

# Step 3: Ingest into ChromaDB
def ingest_chunks(payloads):
    client = PersistentClient(path="./chroma_rich")
    embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="BAAI/bge-base-en-v1.5"
    )
    collection = client.get_or_create_collection(
        name="midland_detailed",
        embedding_function=embedding_func
    )

    documents = [p["chunk_text"] for p in payloads]
    metadatas = [
        {
            "source": p["source"],
            "product_name": p["product_name"],
            "category": p["category"],
            "section": p["section"],
            "charge_type": p["charge_type"]
        }
        for p in payloads
    ]
    ids = [p["chunk_id"] for p in payloads]

    collection.add(documents=documents, metadatas=metadatas, ids=ids)
    print(f"\n✅ Re-ingested {len(payloads)} boosted corporate banking chunks into ChromaDB.")
    
    
# Step 3: Export to CSV
def export_to_csv(payloads, filename="corporate_chunks_preview.csv"):
    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=[
            "chunk_id", "charge_type", "section", "category", "product_name", "source", "chunk_text"
        ])
        writer.writeheader()
        for p in payloads:
            writer.writerow({
                "chunk_id": p["chunk_id"],
                "charge_type": p["charge_type"],
                "section": p["section"],
                "category": p["category"],
                "product_name": p["product_name"],
                "source": p["source"],
                "chunk_text": p["chunk_text"]
            })
    print(f"✅ Exported {len(payloads)} chunks to {filename}")

# Run preview and ingestion
payloads = chunk_and_enrich(raw_text)
export_to_csv(payloads)
# Preview first
for i, p in enumerate(payloads):
    print(f"\n🔹 Chunk {i+1} | ID: {p['chunk_id']}")
    print(f"📌 Section: {p['section']}")
    print(f"📦 Category: {p['category']}")
    print(f"🏷️ Product: {p['product_name']}")
    print(f"🏷️ Charge Type: {p['charge_type']}")
    print(f"📝 Text:\n{p['chunk_text'][:500]}...")

# Uncomment to ingest
# ingest_chunks(payloads)
