# بوابة القرآن — Quran Gateway

> محرك بحث ذكي في آيات القرآن الكريم باستخدام RAG (Retrieval-Augmented Generation)

## 📋 نظرة عامة

بوابة القرآن هي أداة بحث ذكية في نص القرآن الكريم. المستخدم يسأل أي سؤال عن موضوع في القرآن، والنظام:

1. **يبحث** في نص القرآن (RAG) عن الآيات ذات الصلة
2. **يعرض** نص الآيات نفسها كدليل (بالنص العربي الصحيح)
3. **يشرح** علاقة الآيات بسؤال المستخدم
4. **يرفض** التلفيق لو مفيش آيات واضحة الصلة

> ⚠️ **هام**: هذه الأداة **محرك بحث في القرآن** وليست مصدر فتوى أو حكم شرعي.

## 🏗️ Tech Stack

| Layer | Choice | Why |
|-------|--------|-----|
| Backend | Python + FastAPI | Simple, fast for Cloud Run |
| RAG | LangChain (LCEL) | Modern pipe-based chains |
| Embeddings | Gemini (gemini-embedding-001) | Via langchain-google-genai |
| Generation | GROQ API (Llama 3.3 70B) | Fast inference, cost-effective |
| Vector Store | Chroma (local, persisted) | ~6,236 ayahs, no managed DB needed |
| Keyword Retrieval | BM25 | Catches literal matches |
| Frontend | HTML/CSS/JS | Simple chat UI |
| Deploy | Docker + Cloud Run | Standard deployment |

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables

```bash
cp .env.example .env
# Edit .env and add your API keys
```

Required keys:
- `GOOGLE_API_KEY` — From [Google AI Studio](https://aistudio.google.com/)
- `GROQ_API_KEY` — From [Groq Console](https://console.groq.com/)

### 3. Build the Index (One-time)

```bash
# Fetch Quran text from alquran.cloud
python ingestion/fetch_quran.py

# Build Chroma vector index with Gemini embeddings
python ingestion/build_index.py
```

> This only needs to run **once**. The Quran text is immutable.

### 4. Run the Server

```bash
uvicorn app.main:app --reload --port 8080
```

Open http://localhost:8080 in your browser.

## 🐳 Docker

```bash
# Build (after running ingestion locally first!)
docker build -t quran-rag .

# Run
docker run -p 8080:8080 \
  -e GOOGLE_API_KEY=your_key \
  -e GROQ_API_KEY=your_key \
  quran-rag
```

## 📁 Project Structure

```
quran-rag/
├── ingestion/
│   ├── fetch_quran.py      # Fetches text from alquran.cloud → JSON
│   └── build_index.py      # Builds Chroma index with Gemini embeddings
├── app/
│   ├── main.py             # FastAPI app + endpoints
│   ├── chain.py            # LCEL RAG chain (hybrid retrieval + generation)
│   ├── guardrails.py       # Fiqh detection + context threshold
│   └── config.py           # Environment variables
├── frontend/
│   ├── index.html          # Chat UI
│   ├── style.css           # Premium dark theme with RTL
│   └── chat.js             # Chat client logic
├── data/
│   └── quran_docs.json     # Output of fetch_quran.py
├── chroma_db/              # Output of build_index.py
├── requirements.txt
├── Dockerfile
├── .env.example
└── README.md
```

## 🛡️ Guardrails (Non-negotiable)

1. **No fatwa authority** — The tool never issues fiqh rulings as final answers
2. **Verse-backed only** — Every answer cites real ayah references from the index
3. **No fabrication** — If retrieval returns weak/unrelated results, response is "no results found"
4. **temperature=0** — Always, no exceptions
5. **Verbatim text** — Displayed ayah text is exact from source, never paraphrased by LLM

## 📊 Data Source

- **Primary**: [alquran.cloud API](https://alquran.cloud/api) — Free REST API, Uthmani edition
- **Verification**: [Tanzil.net](https://tanzil.net/) — Verified against Madinah Mushaf

## 📜 License

Quran text sourced from alquran.cloud and Tanzil.net. Text is used without modification per their distribution terms.
