import os, time, hashlib
from io import StringIO
from pdfminer.high_level import extract_text
import httpx

ES_URL = os.getenv("ES_URL", "http://localhost:9200")
BASE_DIR = os.path.dirname(__file__)
PDF_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "pdfs"))
INDEX = os.getenv("ES_INDEX", "pdf_docs")

def ensure_index():
    mapping = {
        "settings": {"number_of_shards": 1},
        "mappings": {
            "properties": {
                "filename": {"type": "keyword"},
                "path": {"type": "keyword"},
                "content": {"type": "text"}
            }
        }
    }
    with httpx.Client(timeout=60.0) as c:
        r = c.get(f"{ES_URL}/{INDEX}")
        if r.status_code == 404:
            c.put(f"{ES_URL}/{INDEX}", json=mapping).raise_for_status()

def file_id(path: str) -> str:
    return hashlib.sha1(path.encode()).hexdigest()

def extract_pdf_text(pdf_path: str) -> str:
    try:
        text = extract_text(pdf_path) or ""
        return text.strip()
    except Exception as e:
        print(f"[warn] failed to parse {pdf_path}: {e}")
        return ""

def index_doc(path: str, content: str):
    doc = {
        "filename": os.path.basename(path),
        "path": path,
        "content": content
    }
    with httpx.Client(timeout=60.0) as c:
        c.put(f"{ES_URL}/{INDEX}/_doc/{file_id(path)}", json=doc).raise_for_status()

def main():
    ensure_index()
    seen = {}
    print(f"Watching {PDF_DIR} for PDFs… (index: {INDEX}, ES: {ES_URL})")
    while True:
        try:
            for name in os.listdir(PDF_DIR):
                if not name.lower().endswith('.pdf'):
                    continue
                full = os.path.join(PDF_DIR, name)
                try:
                    mtime = os.path.getmtime(full)
                except FileNotFoundError:
                    continue
                if seen.get(full) == mtime:
                    continue
                text = extract_pdf_text(full)
                if text:
                    index_doc(full, text)
                    print('Indexed:', name, f'({len(text)} chars)')
                else:
                    print('Skipped (no text):', name)
                seen[full] = mtime
        except Exception as e:
            print('[loop warn]', e)
        time.sleep(3)

if __name__ == "__main__":
    main()
