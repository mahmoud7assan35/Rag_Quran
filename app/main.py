"""FastAPI backend لبوابة القرآن."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from app.chain import build_chain

app = FastAPI(title="بوابة القرآن")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ضيّقها لدومين الموقع بتاعك في الإنتاج
    allow_methods=["*"],
    allow_headers=["*"],
)

# Build the RAG chain once at startup
rag_chain = build_chain()

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

# Serve frontend static files
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


class Query(BaseModel):
    question: str


@app.post("/ask")
def ask(query: Query):
    """Process a user question through the RAG chain."""
    return rag_chain.invoke(query.question)


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/")
def serve_frontend():
    """Serve the main frontend page."""
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))
