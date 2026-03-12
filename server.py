import json
import uuid
from typing import Optional

import ollama
from mcp.server.fastmcp import FastMCP

import config

# Initialize FastMCP Server
mcp = FastMCP("LocalRAGMemory")

# Shared DB (same config used by custom seeds/scripts)
db = config.get_db()
ollama_client = ollama.AsyncClient(host=config.OLLAMA_HOST)


@mcp.tool()
async def store_document(title: str, content: str) -> str:
    """
    Store a document in the local vector database for future retrieval.

    Args:
        title: The title of the document
        content: The text content of the document
    """
    try:
        doc_id = str(uuid.uuid4())
        db.store_document(document_id=doc_id, text=content, metadata={"title": title})
        return f"Successfully stored document '{title}' with ID {doc_id}."
    except Exception as e:
        return f"Error storing document: {str(e)}"


@mcp.tool()
async def query_documents(
    query: str,
    num_results: int = 3,
    metadata_filter: Optional[str] = None,
    max_distance: Optional[float] = None,
) -> str:
    """
    Search the local vector database for documents matching the query.

    Args:
        query: The search query
        num_results: The maximum number of results to return
        metadata_filter: Optional JSON string representing metadata filters (e.g., '{"project": "X"}')
        max_distance: Optional maximum distance threshold for results
    """
    try:
        where_dict = None
        if metadata_filter:
            try:
                where_dict = json.loads(metadata_filter)
            except json.JSONDecodeError:
                return "Error: metadata_filter must be a valid JSON string."

        results = db.query_documents(
            query_text=query,
            n_results=num_results,
            where=where_dict,
            max_distance=max_distance,
        )

        if not results:
            return "No matching documents found."

        formatted_response = "Found the following documents:\n\n"
        for i, res in enumerate(results):
            doc_id = res.get("id", "N/A")
            title = res.get("metadata", {}).get("title", "Untitled")
            distance = res.get("distance", 0.0)
            text = res.get("text", "")

            formatted_response += f"--- Result {i+1} (ID: {doc_id}, Distance: {distance:.4f}) ---\n"
            formatted_response += f"Title: {title}\n"
            formatted_response += f"Content: {text[:500]}...\n\n"

        return formatted_response
    except Exception as e:
        return f"Error querying documents: {str(e)}"


@mcp.tool()
async def ask_rag(question: str, num_results: int = 3) -> str:
    """
    Ask a question using Retrieval-Augmented Generation.
    This will search the local vector database for relevant context and then ask the local LLM.

    Args:
        question: The user's question
        num_results: The number of context documents to retrieve
    """
    try:
        # 1. Retrieve context
        results = db.query_documents(query_text=question, n_results=num_results)

        context_parts = []
        for res in results:
            title = res.get("metadata", {}).get("title", "Untitled")
            text = res.get("text", "")
            context_parts.append(f"Document Title: {title}\nContent: {text}")

        context_str = "\n\n".join(context_parts)

        if not context_str:
            context_str = "No relevant context found in local memory."

        # 2. Construct prompt
        prompt = f"""Answer the question based ONLY on the provided context. If the context doesn't contain the answer, say "I don't know based on my local memory".

Context:
{context_str}

Question: {question}
Answer:"""

        # 3. Generate response using local Ollama model
        response = await ollama_client.generate(model=config.OLLAMA_MODEL, prompt=prompt)

        return response["response"]

    except Exception as e:
        return f"Error during RAG operation: {str(e)}"


@mcp.tool()
async def list_documents(limit: int = 50, offset: int = 0) -> str:
    """
    List currently stored documents.

    Args:
        limit: Max number of documents to list.
        offset: Offset for pagination.
    """
    try:
        results = db.list_documents(limit=limit, offset=offset)
        if not results:
            return "No documents found."

        formatted = f"Found {len(results)} chunks/documents:\n\n"
        for r in results:
            meta = r.get("metadata", {})
            title = meta.get("title", "Untitled")
            parent_id = meta.get("parent_id", "N/A")
            formatted += f"- ID: {r['id']} | Parent: {parent_id} | Title: {title}\n"
        return formatted
    except Exception as e:
        return f"Error listing documents: {str(e)}"


@mcp.tool()
async def delete_document(document_id: str) -> str:
    """
    Delete a document from the vector store by ID.
    If the document was chunked, providing its parent_id will delete all its chunks.

    Args:
        document_id: The ID or parent_id of the document to delete.
    """
    try:
        success = db.delete_document(document_id)
        if success:
            return f"Successfully requested deletion for document/chunks with ID: {document_id}"
        return f"Failed to delete document: {document_id}"
    except Exception as e:
        return f"Error deleting document: {str(e)}"


@mcp.tool()
async def export_documents(metadata_filter: Optional[str] = None) -> str:
    """
    Export documents (IDs, text, metadata) from the vector store as JSON.

    Args:
        metadata_filter: Optional JSON string representing metadata filters (e.g., '{"project": "X"}')
    """
    try:
        where_dict = None
        if metadata_filter:
            try:
                where_dict = json.loads(metadata_filter)
            except json.JSONDecodeError:
                return "Error: metadata_filter must be a valid JSON string."

        exported = db.export_documents(where=where_dict)
        if not exported:
            return "No documents to export."

        # Pretty-print JSON so it can be copied and reused in another setup
        return json.dumps(exported, indent=2, ensure_ascii=False)
    except Exception as e:
        return f"Error exporting documents: {str(e)}"


if __name__ == "__main__":
    mcp.run(transport="stdio")
