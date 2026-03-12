import chromadb
from chromadb.utils import embedding_functions
from typing import List, Dict, Any, Optional, cast
from .vector_db import VectorDB


class ChromaProvider(VectorDB):
    def __init__(
        self,
        collection_name: str = "mcp_docs",
        persist_directory: str = "./chroma_db",
        ollama_base_url: str = "http://localhost:11434",
        embedding_model: str = "nomic-embed-text",
    ):
        """
        Initialize ChromaDB with Ollama embeddings.
        """
        self.client = chromadb.PersistentClient(path=persist_directory)

        # Configure the embedding function to use local Ollama
        self.embedding_fn = embedding_functions.OllamaEmbeddingFunction(
            url=f"{ollama_base_url}/api/embeddings", model_name=embedding_model
        )

        from chromadb.api.types import EmbeddingFunction
        self.collection = self.client.get_or_create_collection(
            name=collection_name, embedding_function=cast(EmbeddingFunction, self.embedding_fn)
        )

    def store_document(
        self, document_id: str, text: str, metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Store a document. Chunks the text if it's large.
        """
        if metadata is None:
            metadata = {}

        # Basic chunking: split by roughly 500 characters with 50 overlap
        # In a real system, you might use a proper tokenizing text splitter
        chunk_size = 500
        chunk_overlap = 50

        chunks = []
        if len(text) <= chunk_size:
            chunks = [text]
        else:
            start = 0
            while start < len(text):
                chunks.append(text[start : start + chunk_size])
                start += chunk_size - chunk_overlap

        docs = []
        metas = []
        ids = []

        for i, chunk in enumerate(chunks):
            # Create a unique ID for each chunk based on the document_id
            chunk_id = f"{document_id}_chunk_{i}"
            chunk_meta = metadata.copy()
            chunk_meta["chunk_index"] = i
            chunk_meta["parent_id"] = document_id

            docs.append(chunk)
            metas.append(chunk_meta)
            ids.append(chunk_id)

        self.collection.add(documents=docs, metadatas=metas, ids=ids)

    def query_documents(
        self,
        query_text: str,
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None,
        max_distance: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        """
        Query the documents.
        """
        query_args = {"query_texts": [query_text], "n_results": n_results}

        if where:
            query_args["where"] = cast(Any, where)

        results = self.collection.query(**query_args)

        formatted_results = []
        if results["documents"] and len(results["documents"]) > 0:
            for i in range(len(results["documents"][0])):
                # Extract details for each match
                doc_id = results["ids"][0][i]
                text = results["documents"][0][i]
                metadata = results["metadatas"][0][i] if results["metadatas"] else {}
                distance = results["distances"][0][i] if results["distances"] else 0.0

                if max_distance is not None and distance > max_distance:
                    continue

                formatted_results.append(
                    {
                        "id": doc_id,
                        "text": text,
                        "metadata": metadata,
                        "distance": distance,
                    }
                )

        return formatted_results

    def list_documents(self, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """
        List documents in the collection
        """
        try:
            results = self.collection.get(limit=limit, offset=offset)

            formatted_results = []
            if results["documents"] and len(results["documents"]) > 0:
                for i in range(len(results["documents"])):
                    doc_id = results["ids"][i]
                    text = results["documents"][i]
                    metadata = results["metadatas"][i] if results["metadatas"] else {}

                    formatted_results.append(
                        {"id": doc_id, "text": text, "metadata": metadata}
                    )

            return formatted_results
        except Exception:
            return []

    def delete_document(self, document_id: str) -> bool:
        """
        Delete a document (and all its chunks) by matching the parent_id metadata
        or by exact ID match.
        """
        try:
            # First try deleting by parent_id (if we chunked it)
            self.collection.delete(where={"parent_id": document_id})
            # Also try deleting by explicit ID just in case
            self.collection.delete(ids=[document_id])
            return True
        except Exception:
            return False

    def export_documents(self, where: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Export documents (and their metadata) from the collection.
        """
        try:
            get_args: Dict[str, Any] = {}
            if where:
                get_args["where"] = cast(Any, where)

            results = self.collection.get(**get_args)

            exported: List[Dict[str, Any]] = []
            if results["documents"] and len(results["documents"]) > 0:
                for i in range(len(results["documents"])):
                    doc_id = results["ids"][i]
                    text = results["documents"][i]
                    metadata = results["metadatas"][i] if results["metadatas"] else {}

                    exported.append(
                        {
                            "id": doc_id,
                            "text": text,
                            "metadata": metadata,
                        }
                    )

            return exported
        except Exception:
            return []
