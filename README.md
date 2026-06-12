# 🤖 Customer Support RAG Chatbot

A production-ready Customer Support AI built with **Gemini 2.0 Flash**, **ChromaDB**, and **Streamlit**.

---

## Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set up environment variables
```bash
# Windows
copy .env.example .env

# Mac / Linux
cp .env.example .env
```

Open `.env` and fill in your values:
```
GEMINI_API_KEY=AIza...          # Required — see below
COMPANY_NAME=Your Company
COMPANY_EMAIL=support@company.com
COMPANY_PHONE=+1-800-000-0000
```

**Get a free Gemini API key:** https://aistudio.google.com/app/apikey

### 3. Add documents to `data/`
```
data/
  product-manual.pdf      ← at least 2 PDFs required
  user-guide.pdf
  faq.txt
```

### 4. Index the documents
```bash
python ingest.py
```

### 5. Run the app
```bash
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

---

## Project Structure

```
rag_project/
├── app.py                  ← Streamlit web UI (main entry point)
├── rag_engine.py           ← Gemini + Function Calling logic
├── ingest.py               ← Document indexing script
├── config.py               ← Configuration (reads .env)
├── requirements.txt        ← Python dependencies
├── .env.example            ← Environment variable template
├── data/                   ← Put your PDF/TXT documents here
├── vectorstore/            ← ChromaDB storage (auto-created)
└── utils/
    ├── pdf_processor.py    ← PDF reading & chunking
    ├── vector_store.py     ← ChromaDB wrapper
    └── ticket_manager.py   ← GitHub Issues / local ticket creation
```

---

## Features

| Feature | Details |
|---|---|
| RAG pipeline | Semantic search over PDF/TXT documents |
| Source citations | Returns filename + page number with every answer |
| Function calling | Gemini autonomously decides when to search or create tickets |
| Support tickets | GitHub Issues or local JSON fallback |
| Conversation history | Full multi-turn context maintained |
| File upload | Upload documents directly in the UI |
| Vector storage | ChromaDB — runs locally, no extra API cost |

---

## Ingest Script Options

```bash
python ingest.py              # Index all files in ./data
python ingest.py --clear      # Clear existing index and re-index
python ingest.py --status     # Show current index status
python ingest.py --dir ./my-docs   # Use a custom folder
```

---

## Deploy to HuggingFace Spaces

1. Create a new Space at huggingface.co/spaces (choose **Streamlit** SDK)
2. Push your code:
```bash
git remote add space https://huggingface.co/spaces/USERNAME/SPACE_NAME
git push space main
```
3. In Space **Settings → Secrets**, add `GEMINI_API_KEY` and company variables

---

## Requirements

- Python 3.10+
- `google-genai >= 1.0.0` (new SDK — not `google-generativeai`)
