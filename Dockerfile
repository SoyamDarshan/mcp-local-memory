FROM python:3.10-slim

WORKDIR /app

# Unbuffered I/O so MCP stdio works correctly with Cursor
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY server.py config.py ./
COPY db/ ./db/

# Defaults; override at run time (e.g. -e OLLAMA_HOST=...)
ENV CHROMA_PERSIST_DIR=/app/chroma_db
ENV OLLAMA_HOST=http://host.docker.internal:11434

# Ensure data dir exists (volume mount will overlay this)
RUN mkdir -p /app/chroma_db

# Use exec form so Python receives signals and stdio correctly
CMD ["python", "-u", "server.py"]
