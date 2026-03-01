"""
Shared config and DB factory for the MCP server and any custom scripts (seeds, integrations).
Use the same env vars and get_db() so your scripts and the server share one store.
"""
import os
from typing import Optional

from dotenv import load_dotenv

load_dotenv()

# Same env as server.py — change via .env or environment
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "mcp_docs")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")

# Optional: custom VectorDB implementation (dotted path to a class with same constructor kwargs)
# e.g. VECTOR_DB_PROVIDER=my_plugin.my_db.CustomProvider
VECTOR_DB_PROVIDER = os.getenv("VECTOR_DB_PROVIDER", "").strip()


def get_db():
    """
    Return the configured VectorDB instance (shared by server and your scripts).
    Uses ChromaProvider by default; set VECTOR_DB_PROVIDER to use a custom class.
    """
    if VECTOR_DB_PROVIDER:
        from importlib import import_module
        mod_path, _, class_name = VECTOR_DB_PROVIDER.rpartition(".")
        mod = import_module(mod_path)
        cls = getattr(mod, class_name)
        return cls(
            collection_name=COLLECTION_NAME,
            persist_directory=CHROMA_PERSIST_DIR,
            ollama_base_url=OLLAMA_HOST,
            embedding_model=EMBEDDING_MODEL,
        )
    from db.chroma_db import ChromaProvider
    return ChromaProvider(
        collection_name=COLLECTION_NAME,
        persist_directory=CHROMA_PERSIST_DIR,
        ollama_base_url=OLLAMA_HOST,
        embedding_model=EMBEDDING_MODEL,
    )
