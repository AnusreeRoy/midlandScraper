from chromadb import PersistentClient
from datetime import datetime
# Connect to your ChromaDB
client = PersistentClient(path="./chroma_rich")
collection = client.get_collection("midland_detailed")

#check for specific keywords in the chunks
# # Keywords to look for
# target_keywords = ["cheif technology officer", "cto",  "Mr. Md. Nazmul Huda Sarkar"]

# # Fetch all documents
# data = collection.get(include=["documents", "metadatas"])

# # Scan and collect matches
# matches = []
# for doc, meta in zip(data["documents"], data["metadatas"]):
#     doc_lower = doc.lower()
#     if any(keyword in doc_lower for keyword in target_keywords):
#         matches.append({
#             "source": meta.get("url", "Unknown"),
#             "section": meta.get("section", "Unknown"),
#             "category": meta.get("category", "Unknown"),
#             "snippet": doc.strip()[:500]
#         })

# # Print results
# if matches:
#     print(f"✅ Found {len(matches)} chunks mentioning the MD:\n")
#     for m in matches:
#         print(f"🔗 Source: {m['source']}")
#         print(f"📌 Section: {m['section']} | Category: {m['category']}")
#         print(f"✂️ Snippet:\n{m['snippet']}\n{'-'*60}\n")
# else:
#     print("❌ No matching chunks found.")


# URL you want to inspect
target_url = "https://www.midlandbankbd.net/deposit-rates/"

# Fetch all documents with metadata
data = collection.get(include=["documents", "metadatas"])

# Filter documents by the target URL
matches = []
for doc, meta, chunk_id in zip(data["documents"], data["metadatas"], data["ids"]):
    if meta.get("url") == target_url:
        matches.append({
            "id": chunk_id,
            "meta": meta,
            "snippet": doc.strip()[:5000]
        })

# Print the matched content
if matches:
    print(f"✅ Found {len(matches)} chunks from the target URL:\n")
    for m in matches:
        print(f"🆔 Chunk ID: {m['id']}")
        print("📌 Metadata:")
        for k, v in m["meta"].items():
            print(f"   {k}: {v}")
        print("✂️ Snippet:\n")
        print(m["snippet"])
        print("-"*60)
else:
    print("❌ No chunks found for the specified URL.")



# #check pdf scraped data 
# target_url = "https://www.midlandbankbd.net/branches/"

# data = collection.get(include=["documents", "metadatas"])

# matches = []
# for doc, meta, chunk_id in zip(data["documents"], data["metadatas"], data["ids"]):
#     if meta.get("url") == target_url.strip():
#         matches.append({
#             "id": chunk_id,
#             "section": meta.get("section", "Unknown"),
#             "category": meta.get("category", "Unknown"),
#             "snippet": doc.strip()[:5000]
#         })

# if matches:
#     print(f"✅ Found {len(matches)} chunks from the target URL:\n")
#     for m in matches:
#         print(f"📌 Section: {m['section']} | Category: {m['category']}")
#         print(f"✂️ Snippet:\n{m['snippet']}\n{'-'*60}\n")
#         print(f"🆔 Chunk ID: {m['id']}")
# else:
#     print("❌ No chunks found for the specified URL.")


#extracted chunks of scraped pdfs in csv format
# # def export_chunks_for_tagging(collection, target_source: str, output_file="chunks_for_tagging.csv"):
#     data = collection.get(include=["documents", "metadatas"])
    
#     filtered = [
#         (doc, meta, doc_id)
#         for doc, meta, doc_id in zip(data["documents"], data["metadatas"], data["ids"])
#         if meta.get("source") == target_source
#     ]
    
#     with open(output_file, "w", newline="", encoding="utf-8") as f:
#         writer = csv.writer(f)
#         writer.writerow([
#             "chunk_id", 
#             "chunk_text", 
#             "source", 
#             "existing_product_name", 
#             "manual_product_name"
#         ])
        
#         for doc, meta, doc_id in filtered:
#             existing = meta.get("product_name", [""])[0]
#             source = meta.get("source", "unknown")
#             writer.writerow([doc_id, doc, source, existing, ""])
    
#     print(f"✅ Exported {len(filtered)} chunks from source: {target_source}")
    
    
# export_chunks_for_tagging(collection, target_url, output_file="mdb_chunks_for_tagging.csv")



#reingest chunks with manual tags
# def ingest_manual_tags(collection, input_file="chunks_for_tagging.csv"):
#     with open(input_file, newline="", encoding="utf-8") as f:
#         reader = csv.DictReader(f)
#         updates = [row for row in reader if row["manual_product_name"].strip()]
    
#     for row in updates:
#         doc_id = row["chunk_id"]
#         doc = collection.get(ids=[doc_id], include=["documents", "metadatas"])
        
#         enriched_meta = dict(doc["metadatas"][0])  # make a clean copy
#         enriched_meta.update({
#             "product_name": row["manual_product_name"].strip(),  # ✅ string, not list
#             "confidence": "manual",
#             "version": "v2-manual",
#             "tagged_by": "Anusree",
#             "tagged_at": datetime.now().isoformat()
#         })
        
#         collection.update(ids=[doc_id], metadatas=[enriched_meta])
    
#     print(f"✅ Updated {len(updates)} chunks with manual product names")



# ingest_manual_tags(collection, input_file="mdb_chunks_for_tagging.csv")

#check pdf data
# target_url = "https://www.midlandbankbd.net/wp-content/uploads/2025/08/SOC-General-Banking_2025.pdf"

# data = collection.get(include=["documents", "metadatas"])

# matches = []
# for doc, meta in zip(data["documents"], data["metadatas"]):
#     if meta.get("source") == target_url.strip():
#         matches.append({
#             "section": meta.get("section", "Unknown"),
#             "category": meta.get("category", "Unknown"),
#             "product_name": meta.get("product_name", "❌ Not Tagged"),
#             "confidence": meta.get("confidence", "Unknown"),
#             "tagged_by": meta.get("tagged_by", "Unknown"),
#             "tagged_at": meta.get("tagged_at", "Unknown"),
#             "snippet": doc.strip()[:5000]
#         })

# if matches:
#     print(f"✅ Found {len(matches)} chunks from the target URL:\n")
#     for m in matches:
#         print(f"📌 Section: {m['section']} | Category: {m['category']}")
#         print(f"🏷️ Product Name: {m['product_name']} | Confidence: {m['confidence']}")
#         print(f"👤 Tagged By: {m['tagged_by']} | 🕒 Tagged At: {m['tagged_at']}")
#         print(f"✂️ Snippet:\n{m['snippet']}\n{'-'*60}\n")
# else:
#     print("❌ No chunks found for the specified URL.")


# chunk_id = "5245fe699725b3389b35c0bb58f80b5e23ec3056c7e79a8a684f4f250c92e562"

# # Fetch the chunk by ID
# result = collection.get(ids=[chunk_id], include=["documents", "metadatas"])

# if result and result["ids"]:
#     print(f"🆔 Chunk ID: {result['ids'][0]}")
#     print(f"📌 Section: {result['metadatas'][0].get('section','Unknown')} | "
#           f"Category: {result['metadatas'][0].get('category','Unknown')}")
#     print(f"🔗 Source: {result['metadatas'][0].get('source','Unknown')}")
#     print("✂️ Snippet:\n")
#     print(result["documents"][0][:2000])  # limit output length
# else:
#     print("❌ No chunk found with that ID")
