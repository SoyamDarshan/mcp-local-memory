from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class VectorDB(ABC):
    """
    Abstract base class for vector database operations.
    """

    @abstractmethod
    def store_document(
        self, document_id: str, text: str, metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Store a document in the vector database.

        Args:
            document_id: A unique identifier for the document
            text: The text content of the document
            metadata: Optional metadata to associate with the document
        """

    @abstractmethod
    def query_documents(
        self,
        query_text: str,
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None,
        max_distance: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        """
        Query the vector database for similar documents.

        Args:
            query_text: The query string
            n_results: Number of top results to return

        Returns:
            A list of dictionaries containing 'id', 'text', 'metadata', and 'distance'
        """

    @abstractmethod
    def list_documents(self, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """
        List documents in the vector database.

        Args:
            limit: Maximum number of documents to return
            offset: Number of documents to skip

        Returns:
            A list of dictionaries containing 'id', 'text', and 'metadata'
        """

    @abstractmethod
    def delete_document(self, document_id: str) -> bool:
        """
        Delete a document from the vector database by ID.

        Args:
            document_id: A unique identifier for the document

        Returns:
            True if deleted successfully, False otherwise
        """

    @abstractmethod
    def export_documents(self, where: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Export documents (and their metadata) from the vector database.

        Args:
            where: Optional metadata filter (implementation-specific)

        Returns:
            A list of dictionaries containing at least 'id', 'text', and 'metadata'
        """
