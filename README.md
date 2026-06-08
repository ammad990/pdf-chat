# PDF Chat (Elasticsearch, No Docker)

Drop PDFs into a folder, then ask questions in a chat UI that searches those PDFs with Elasticsearch.

This repo is designed to run on **Codeanywhere** (or any Ubuntu box) **without Docker**.

## 1) Install Elasticsearch (APT)

```bash
sudo apt-get update
sudo apt-get install -y apt-transport-https wget gnupg

wget -qO - https://artifacts.elastic.co/GPG-KEY-elasticsearch | sudo gpg --dearmor -o /usr/share/keyrings/elastic-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/elastic-keyring.gpg] https://artifacts.elastic.co/packages/8.x/apt stable main" |   sudo tee /etc/apt/sources.list.d/elastic-8.x.list

sudo apt-get update
sudo apt-get install -y elasticsearch

# DEV ONLY: turn off security for local demo
echo "xpack.security.enabled: false" | sudo tee -a /etc/elasticsearch/elasticsearch.yml

sudo systemctl enable elasticsearch
sudo systemctl start elasticsearch

curl http://localhost:9200
```

## 2) Set up this app

```bash
# clone or upload these files
cd ~/pdf-chat/app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create the PDFs folder if it doesn't exist:
```bash
mkdir -p ~/pdf-chat/pdfs
```

## 3) Run the three processes (three terminals)

**A — Ingest watcher (indexes new/changed PDFs):**
```bash
cd ~/pdf-chat/app
source .venv/bin/activate
python ingest.py
```

**B — API (FastAPI on port 8000):**
```bash
cd ~/pdf-chat/app
source .venv/bin/activate
uvicorn chat_api:app --host 0.0.0.0 --port 8000
```

**C — UI (Streamlit on port 8501):**
```bash
cd ~/pdf-chat/app
source .venv/bin/activate
streamlit run ui.py --server.port 8501 --server.address 0.0.0.0
```

In Codeanywhere, open/preview **port 8501** to use the chat UI.

## Notes

- Uses **pdfminer.six** (no Java) to extract text from PDFs.
- Uses **BM25** (standard full‑text) in Elasticsearch. You can later enable **ELSER** or **vector search** for smarter matching.
- Environment variables:
  - `ES_URL` (default: `http://localhost:9200`)
  - `ES_INDEX` (default: `pdf_docs`)
  - `API_URL` for the Streamlit UI (default: `http://localhost:8000/chat`)

## Folder layout

```
pdf-chat/
  pdfs/           # put PDFs here
  app/
    ingest.py
    chat_api.py
    ui.py
    requirements.txt
    README.md
```

## Troubleshooting

- If the ingester logs "Skipped (no text)", your PDF may be scanned images. Add OCR (e.g., `ocrmypdf`) before ingest.
- If Codeanywhere blocks ports, use its "Open Port" UI to expose 8000 and 8501, or just 8501 (the UI talks to the API).
- For production, enable Elasticsearch security and add authentication/TLS.
