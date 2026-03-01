# mcp-local-memory

Local RAG MCP server for code editors: store and query documents in a vector DB (ChromaDB + Ollama embeddings), then answer questions with retrieval-augmented generation via a local LLM (Ollama).

## Features

- **store_document** — Store text with a title; long content is chunked automatically.
- **query_documents** — Semantic search with optional metadata filters and distance threshold.
- **ask_rag** — Retrieve relevant chunks and generate an answer using only that context (Ollama).
- **list_documents** / **delete_document** — Inspect and remove stored items.

All embeddings and (optionally) generation run locally via Ollama; no data leaves your machine.

## Requirements

- Python 3.10+
- [Ollama](https://ollama.com) running with `nomic-embed-text` (embeddings) and a chat model (e.g. `llama3`)

## Setup

```bash
python -m venv venv
source venv/bin/activate   # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

Optional: copy `.env.example` to `.env` and set:

- `OLLAMA_HOST` (default: `http://localhost:11434`)
- `OLLAMA_MODEL` (default: `llama3`)
- `CHROMA_PERSIST_DIR` (default: `./chroma_db`)
- `COLLECTION_NAME` (default: `mcp_docs`)

## Run as MCP server (stdio)

```bash
python server.py
```

For Cursor IDE, see [RAG_ANALYSIS.md](RAG_ANALYSIS.md) — add the server via `.cursor/mcp.json` or Settings → Tools & MCP.

## License

MIT
