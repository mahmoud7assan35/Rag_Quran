"""قراءة الـ environment variables وإعدادات التطبيق."""

import os
from dotenv import load_dotenv

load_dotenv()

# Google Gemini API key (for embeddings)
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

# GROQ API key (for generation LLM)
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Chroma DB path
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "chroma_db")

# Quran docs JSON path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QURAN_DOCS_PATH = os.getenv("QURAN_DOCS_PATH", os.path.join(BASE_DIR, "data", "quran_docs.json"))

# LLM model name on GROQ (Active models: openai/gpt-oss-120b or qwen/qwen3.6-27b)
GROQ_MODEL_NAME = os.getenv("GROQ_MODEL_NAME", "openai/gpt-oss-120b")

# Embedding model name
EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME", "models/gemini-embedding-001")
