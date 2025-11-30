
import os, re, json, hashlib, time, requests
from bs4 import BeautifulSoup
from datetime import datetime
from pathlib import Path
import chromadb
from chromadb.utils import embedding_functions
from difflib import get_close_matches
SAVE_HTML = Path("data/focused_html/")
SAVE_HTML.mkdir(parents=True, exist_ok=True)

with open("product_categories.json", "r", encoding="utf-8") as f:
    PRODUCT_CATEGORY_MAP = json.load(f)

client = chromadb.PersistentClient(path="./chroma_rich")
embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="BAAI/bge-base-en-v1.5")
collection = client.get_or_create_collection(name="midland_detailed", embedding_function=embedding_func)

import json
from pathlib import Path

SAVED_LINKS_PATH = Path("saved_links.json")

def clean(text):
    return re.sub(r'\s+', ' ', text.strip())

def extract_structured_chunks(soup):
    main = soup.find("main") or soup.body or soup
    if not main:
        return []

    sections = []
    current_section = {"heading": "General", "body": []}

    for tag in main.find_all(['h2', 'h3', 'p', 'ul', 'ol', 'div', 'span', 'table']):
        if tag.name in ['h2', 'h3']:
            if current_section["body"]:
                sections.append(current_section)
            current_section = {"heading": clean(tag.get_text()), "body": []}

        elif tag.name in ['p', 'div', 'span']:
            text = clean(tag.get_text())
            if len(text.split()) > 4 and not text.lower().startswith("read more"):
                current_section["body"].append(text)

        elif tag.name in ['ul', 'ol']:
            items = [clean(li.get_text()) for li in tag.find_all('li') if len(li.get_text().split()) > 3]
            if items:
                current_section["body"].append(" • ".join(items))

        elif tag.name == 'table':
            for row in tag.find_all('tr'):
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 2:
                    key = clean(cells[0].get_text())
                    value = clean(cells[1].get_text())
                    if key and value:
                        current_section["body"].append(f"{key} – {value}")

    if current_section["body"]:
        sections.append(current_section)

    structured_chunks = []
    for sec in sections:
        chunk_text = f"{sec['heading']} – {' '.join(sec['body'])}"
        if len(chunk_text.split()) > 15:
            structured_chunks.append({
                "text": chunk_text,
                "heading": sec["heading"]
            })
    print(f"🧪 Extracted {len(structured_chunks)} chunks from HTML.")

    return structured_chunks

def save_scraped_link(url, category):
    links = []
    if SAVED_LINKS_PATH.exists():
        with open(SAVED_LINKS_PATH, "r", encoding="utf-8") as f:
            try:
                links = json.load(f)
            except json.JSONDecodeError:
                links = []

    # Avoid duplicates
    if not any(link["url"] == url for link in links):
        links.append({
            "url": url,
            "category": category
        })
        with open(SAVED_LINKS_PATH, "w", encoding="utf-8") as f:
            json.dump(links, f, indent=2)
        print(f"📝 Saved link info for {url}")
    else:
        print(f"⚠️ Link {url} already recorded in {SAVED_LINKS_PATH}")

def extract_and_store_with_custom_category(url, custom_category):
    try:
        print(f"🔍 Scraping with custom category: {url}")
        res = requests.get(url, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        title = soup.title.string.strip() if soup.title else "Untitled"
        chunks = extract_structured_chunks(soup)
        if not chunks:
            print(f"⚠️  No valid chunks found in: {url}")

        for i, c in enumerate(chunks):
            doc_id = hashlib.sha256(f"{url}_{i}".encode()).hexdigest()
            collection.add(
                ids=[doc_id],
                documents=[c["text"]],
                metadatas=[{
                    "url": url,
                    "title": title,
                    "section": c["heading"],
                    "category": custom_category,  # ✅ override here
                    "chunk_index": i,
                    "scraped_at": datetime.now().isoformat()
                }]
            )

        SAVE_HTML.joinpath(f"{hashlib.md5(url.encode()).hexdigest()}.html").write_text(res.text, encoding="utf-8")
        print(f"✅ Stored {len(chunks)} chunks from {url} in '{custom_category}' category")

        # Save the URL + category to saved_links.json
        save_scraped_link(url, custom_category)

    except Exception as e:
        print(f"❌ Failed to scrape {url}: {e}")


if __name__ == "__main__":
    url = "https://www.midlandbankbd.net/mdb-freelance-erq-account/"
    category = "Savings"
    extract_and_store_with_custom_category(url, category)
