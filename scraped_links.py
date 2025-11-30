import json
from chromadb import PersistentClient

# Connect to your ChromaDB collection
client = PersistentClient(path="./chroma_rich")
collection = client.get_collection("midland_detailed")

# Fetch all metadata
data = collection.get(include=["metadatas"])

# # Extract (url, category) pairs
# results = []
# for meta in data["metadatas"]:
#     url = meta.get("url")
#     category = meta.get("category", "Uncategorized")
#     if url:
#         results.append({"url": url, "category": category.title()})

# # Deduplicate by (url, category)
# unique_entries = {json.dumps(r): r for r in results}.values()

# # Save to JSON
# output_file = "scraped_links_with_categories2.json"
# with open(output_file, "w", encoding="utf-8") as f:
#     json.dump(list(unique_entries), f, indent=2, ensure_ascii=False)

# print(f"✅ Exported {len(unique_entries)} unique links with categories to {output_file}")

# target_id = "ExiseDuty315b0463e0"  # Replace with your actual chunk_id

# data = collection.get(include=["documents", "metadatas"])

# matches = []
# for doc, meta, chunk_id in zip(data["documents"], data["metadatas"], data["ids"]):
#     if chunk_id == target_id:
#         matches.append({
#             "id": chunk_id,
#             "section": meta.get("section", "Unknown"),
#             "category": meta.get("category", "Unknown"),
#             "snippet": doc.strip()[:5000]
#         })

# if matches:
#     print(f"✅ Found {len(matches)} chunk(s) with ID '{target_id}':\n")
#     for m in matches:
#         print(f"🆔 Chunk ID: {m['id']}")
#         print(f"📌 Section: {m['section']} | Category: {m['category']}")
#         print(f"source: {meta.get('source')}")
#         print(f"✂️ Snippet:\n{m['snippet']}\n{'-'*60}\n")
# else:
#     print(f"❌ No chunk found with ID '{target_id}'.")
