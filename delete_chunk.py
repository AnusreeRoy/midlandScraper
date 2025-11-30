
from chromadb import PersistentClient
from datetime import datetime
# Connect to your ChromaDB
client = PersistentClient(path="./chroma_rich")
collection = client.get_collection("midland_detailed")
# Get all IDs from the target source
target_url = ""
data = collection.get(include=["documents", "metadatas"])

# ids_to_delete = [
#     doc_id for doc_id, meta in zip(data["ids"], data["metadatas"])
#     if meta.get("source") == target_url
# ]

# for doc_id, meta in zip(data["ids"], data["metadatas"]):
#     if meta.get("source") == target_url:
#         print(f"🗑️ Will delete: {doc_id} | Product: {meta.get('product_name', 'Unknown')}")

# # Delete them
# if ids_to_delete:
#     collection.delete(ids=ids_to_delete)
#     print(f"✅ Deleted {len(ids_to_delete)} old chunks from source.")
# else:
#     print("⚠️ No chunks found to delete.")


# url = "https://www.midlandbankbd.net/deposit-rates/"


# results = collection.get(where={"url": url})
# print(f"Found {len(results['ids'])} documents for {url}")

# for i, doc_text in enumerate(results["documents"]):
#     print(f"\n--- Chunk {i+1} ---")
#     print(doc_text)


# # Delete old docs
# collection.delete(where={"url": url})
# print(f"🗑️ Deleted old documents with wrong category.")


collection.delete(ids="7c14cc2dec22ce1a8fdb8fa0344853ff6f832b573da6d734fc4a4d74ec339f66")
print(f"✅ Deleted old chunk with ID: ")




# results = collection.query(query_texts=["Excise Duty SRO 136"], n_results=5)
# for doc in results["documents"]:
#     print(doc[0][:500])  # preview first 500 chars

# for doc, meta, chunk_id in zip(data["documents"], data["metadatas"], data["ids"]):
#     if "Excise Duty SRO-159-2025" in meta.get("product_name", ""):
#         print(f"\nFound chunk ID: {chunk_id}")
#         print(f"Source: {meta.get('source', 'Unknown')}")
#         print(f"Content Preview:\n{doc[:500]}")


# target_phrase = "General – MDB EXCISE DUTY Excise Duty SRO 136-আইন-2024-242 MDB EXCISE DUTY Excise Duty SRO 136-আইন-2024-242 MDB EXCISE DUTY Excise Duty SRO 136-আইন-2024-242 MDB EXCISE DUTY Excise Duty SRO 136-আইন-2024-242 MDB EXCISE DUTY Excise Duty SRO 136-আইন-2024-242 MDB EXCISE DUTY Excise Duty SRO 136-আইন-2024-242"

# # Get all chunks (or a reasonable batch)
# data = collection.get(include=["documents", "metadatas"])

# matches = []
# for doc, meta, chunk_id in zip(data["documents"], data["metadatas"], data["ids"]):
#     if target_phrase in doc:
#         matches.append({
#             "id": chunk_id,
#             "source": meta.get("source", "Unknown"),
#             "section": meta.get("section", "Unknown"),
#             "category": meta.get("category", "Unknown"),
#             "snippet": doc[:500]
#         })

# # Print results
# if matches:
#     print(f"✅ Found {len(matches)} matching chunks:\n")
#     for m in matches:
#         print(f"🆔 Chunk ID: {m['id']}")
#         print(f"🔗 Source: {m['source']}")
#         print(f"📌 Section: {m['section']} | Category: {m['category']}")
#         print(f"✂️ Snippet:\n{m['snippet']}\n{'-'*60}")
# else:
#     print("❌ No chunks found containing the target phrase.")



# chunk_id = "3c3240593c5ed8cabbe4ffce4fdbd9cfea14ceb4473c15d47ae05569d4894acc"

# result = collection.get(
#     ids=[chunk_id],
#     include=["documents", "metadatas"]
# )

# # Print the content and metadata
# print("🆔 Chunk ID:", chunk_id)
# print("📄 Document Content:\n", result["documents"][0])
# print("🧾 Metadata:\n", result["metadatas"][0])
