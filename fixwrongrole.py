import re
from chromadb import PersistentClient

# 🔗 Connect to your ChromaDB instance
client = PersistentClient(path="./chroma_rich")
collection = client.get_collection("midland_detailed")

# 🧠 Define correct role mappings
role_fixes = {
    "md. ahsan-uz zaman": {
        "chairman": False,  # ❌ Incorrect for this name
        "ceo": True,
        "managing director": True
    }
}

def clean_roles(text):
    updated = text

    # Case-insensitive matching
    pattern = re.compile(
        r"(Mr\.?\s*)?Md\.?\s*Ahsan-uz\s*Zaman\s*(Managing Director and CEO\s*Chairman)", 
        re.IGNORECASE
    )

    def replacer(match):
        # Reconstruct without 'Chairman'
        name_prefix = match.group(1) or ""
        role_chain = match.group(2).replace("Chairman", "").strip()
        return f"{name_prefix}Md. Ahsan-uz Zaman {role_chain}"

    updated = re.sub(pattern, replacer, updated)

    return updated

# 📦 Get ChromaDB documents
data = collection.get(include=["documents", "metadatas"])
doc_ids = data["ids"]
fix_count = 0

# 🔍 Scan for issues in both 'management' and 'leadership' documents
for idx, (doc, meta) in enumerate(zip(data["documents"], data["metadatas"])):
    category = meta.get("category", "").lower()
    if any(tag in category for tag in ["management", "leadership", "general", "senior management team"]):
        print(f"📌 Found category: {meta.get('category')} for ID: {doc_ids[idx]}")
        cleaned_doc = clean_roles(doc)
        if cleaned_doc != doc:
            collection.update(ids=[doc_ids[idx]], documents=[cleaned_doc])
            fix_count += 1
            print(f"✅ Updated: {meta.get('title', doc_ids[idx])}")

print(f"\n🎯 Cleanup complete: {fix_count} document(s) corrected.")
