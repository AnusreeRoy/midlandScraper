import os, re, json, hashlib, time, requests
from bs4 import BeautifulSoup
from datetime import datetime
from pathlib import Path
import chromadb
from chromadb.utils import embedding_functions
from difflib import get_close_matches

# === Paths & Config ===
BASE_DOMAIN = "https://www.midlandbankbd.net"
SEED_URLS = [
    # "https://www.midlandbankbd.net/mdb-personal/",
    # "https://www.midlandbankbd.net/savings-products/",
    # "https://www.midlandbankbd.net/loan-products/",
    # "https://www.midlandbankbd.net/retail_others/",
    # "https://www.midlandbankbd.net/mdb-saalam/",
    # "https://www.midlandbankbd.net/senior-executives/",
    # "https://www.midlandbankbd.net/board-of-directors/",
    # "https://www.midlandbankbd.net/contact-us/",
    # "https://www.midlandbankbd.net/management-committee/",
    # "https://www.midlandbankbd.net/about-us/",
    # "https://www.midlandbankbd.net/mdb-profile/",
    # "https://www.midlandbankbd.net/branches/",
    # "https://www.midlandbankbd.net/vision-and-mission/",
    # "https://www.midlandbankbd.net/green-banking/",
    # "https://www.midlandbankbd.net/sponsor-shareholders/",
    # "https://www.midlandbankbd.net/message-from-md-ceo/",
    # "https://www.midlandbankbd.net/logo-and-corporate-values/",
    # "https://www.midlandbankbd.net/shariah_supervisory_council/"
#     "https://www.midlandbankbd.net/mdb-amar-bari/",
#         "https://www.midlandbankbd.net/e_saver/",
#         "https://www.midlandbankbd.net/mdb-kotipoti/",
#         "https://www.midlandbankbd.net/mdb-gift-cheque/",
#         "https://www.midlandbankbd.net/mdb-cpp-savings/"
 ]

SAVE_HTML = Path("data/focused_html/")
SAVE_HTML.mkdir(parents=True, exist_ok=True)

with open("product_categories.json", "r", encoding="utf-8") as f:
    PRODUCT_CATEGORY_MAP = json.load(f)

client = chromadb.PersistentClient(path="./chroma_rich")
embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="BAAI/bge-base-en-v1.5")
collection = client.get_or_create_collection(name="midland_detailed", embedding_function=embedding_func)

# === Helper Functions ===
def clean(text):
    return re.sub(r'\s+', ' ', text.strip())


def infer_category_by_product_name(soup):
    all_products = list(PRODUCT_CATEGORY_MAP.keys())
    candidates = []

    if soup.title:
        candidates.append(soup.title.get_text(strip=True))

    for tag in soup.find_all(['h1', 'h2', 'h3', 'strong', 'b']):
        txt = tag.get_text(strip=True)
        if len(txt.split()) >= 2:
            candidates.append(txt)

    for candidate in candidates:
        text = candidate.lower()

        # ❗Skip misleading or hybrid pages
        if any(keyword in text for keyword in ["offshore", "corporate", "faq", "disclaimer"]):
            continue

        matches = get_close_matches(text, [p.lower() for p in all_products], n=1, cutoff=0.75)

        if matches:
            for p in all_products:
                if p.lower() == matches[0]:
                    return PRODUCT_CATEGORY_MAP[p]

    return None


def infer_category_from_url(url):
    path = url.lower()

    if re.search(r'/e-saver|super-saver|school-saver|college-saver|sathi|retail-account|interest-first|savings-product|fixed-deposit|/savings', path):
        return "savings"
    elif "/deposit-schemes" in path:
        return "deposits"
    elif "/loan-products" in path:
        return "loans"
    elif "/cards" in path or "/debit-card" in path:
        return "cards"
    elif any(x in path for x in ["digital", "jhotpot", "achallan"]):
        return "digital"
    elif "saalam" in path or "/islamic-banking" in path:
        return "islamic"
    elif any(x in path for x in ["board", "management", "executive"]):
        return "leadership"
    elif "contact" in path or "branches" in path:
        return "contact"
    elif "agent-banking" in path or "agentbanking" in path:
       return "agent-banking"
    return "general"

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

SCRAPED_LINKS = []
def extract_and_store(url):
    try:
        print(f"🔍 Scraping: {url}")
        res = requests.get(url, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        title = soup.title.string.strip() if soup.title else "Untitled"
        category = infer_category_by_product_name(soup) or infer_category_from_url(url)
        if category == "general":
            print(f"👀 [Unmapped product or unknown page] {title} from {url}")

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
                    "category": category,
                    "chunk_index": i,
                    "scraped_at": datetime.now().isoformat()
                }]
            )

        SAVE_HTML.joinpath(f"{hashlib.md5(url.encode()).hexdigest()}.html").write_text(res.text, encoding="utf-8")
        print(f"✅ Stored {len(chunks)} chunks from {url} in '{category}' category")

    except Exception as e:
        print(f"❌ Failed to scrape {url}: {e}")

def get_internal_links(base_url):
    try:
        res = requests.get(base_url, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")
        links = set()
        for a in soup.find_all("a", href=True):
            href = a["href"]
            full_url = href if href.startswith("http") else BASE_DOMAIN + href
            if full_url.startswith(BASE_DOMAIN) and full_url != base_url:
                links.add(full_url)
        return sorted(list(links))
    except Exception as e:
        print(f"[WARN] Couldn't extract links from {base_url}: {e}")
        return []

def run_scraper():
    visited = set()
    for seed in SEED_URLS:
        sub_links = get_internal_links(seed)
        all_links = [seed] + sub_links
        for link in all_links:
            if link not in visited:
                extract_and_store(link)
                visited.add(link)
                time.sleep(1.25)

    print(f"\n📚 Final ChromaDB count: {collection.count()} documents")

# if __name__ == "__main__":
#     run_scraper()

# with open("scraped_links.txt", "w", encoding="utf-8") as f:
#     for link in SCRAPED_LINKS:
#         f.write(link + "\n")
# print("✅ Scraping completed. Check 'scraped_links.txt' for all visited URLs.")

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

    except Exception as e:
        print(f"❌ Failed to scrape {url}: {e}")

extract_and_store_with_custom_category(
    "https://www.midlandbankbd.net/deposit-rates/",
    "deposit rates"
)
results = collection.get(where={"category": "deposit rates"})
print(f"📊 Found {len(results['documents'])} chunks under 'deposit rates'")
