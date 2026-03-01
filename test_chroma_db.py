import pytest
import shutil
import os
from typing import Dict, Any

from db.chroma_db import ChromaProvider

# Use a test directory for persistent DB
TEST_CHROMA_DIR = "./test_chroma_db"
TEST_COLLECTION = "test_mcp_docs"

@pytest.fixture(scope="function")
def db_provider():
    import uuid
    # Use a unique directory for each test to avoid lock issues in persistent chroma
    unique_dir = f"{TEST_CHROMA_DIR}_{uuid.uuid4().hex[:8]}"
    
    # Setup
    if os.path.exists(unique_dir):
        shutil.rmtree(unique_dir)
        
    provider = ChromaProvider(
        collection_name=TEST_COLLECTION,
        persist_directory=unique_dir
    )
    yield provider
    
    # Teardown
    if os.path.exists(unique_dir):
        shutil.rmtree(unique_dir)

def test_store_and_query_basic(db_provider):
    """Test storing a small document and querying it."""
    doc_id = "doc1"
    text = "The quick brown fox jumps over the lazy dog."
    metadata = {"title": "Fox Story"}
    
    db_provider.store_document(document_id=doc_id, text=text, metadata=metadata)
    
    # Query for something similar
    results = db_provider.query_documents(query_text="A fast auburn fox", n_results=1)
    
    assert len(results) == 1
    assert "fox" in results[0]["text"].lower()
    assert results[0]["metadata"]["title"] == "Fox Story"
    assert results[0]["metadata"]["parent_id"] == "doc1"

def test_store_document_chunking(db_provider):
    """Test that a large document is properly chunked."""
    doc_id = "large_doc"
    # Create a string of length 1500 (approx 3 chunks with overlap)
    text = "A" * 1500 
    
    db_provider.store_document(document_id=doc_id, text=text, metadata={"title": "Long A"})
    
    docs = db_provider.list_documents(limit=10)
    
    # Should be about 4 chunks (500 size, 50 overlap: 0-500, 450-950, 900-1400, 1350-1500)
    assert len(docs) == 4
    
    # All chunks should have the same parent_id
    for doc in docs:
        assert doc["metadata"]["parent_id"] == doc_id
        assert doc["id"].startswith("large_doc_chunk_")

def test_list_documents(db_provider):
    """Test listing documents with pagination."""
    doc_ids = ["test1", "test2", "test3"]
    for d_id in doc_ids:
        db_provider.store_document(document_id=d_id, text=f"Content for {d_id}")
        
    docs = db_provider.list_documents()
    assert len(docs) == 3
    
    # Test pagination
    docs_paged = db_provider.list_documents(limit=2, offset=0)
    assert len(docs_paged) == 2
    
def test_delete_document(db_provider):
    """Test deleting documents logic."""
    doc_id = "to_delete"
    doc_id_keep = "to_keep"
    
    db_provider.store_document(document_id=doc_id, text="A" * 800) # Makes 2 chunks
    db_provider.store_document(document_id=doc_id_keep, text="Small text") # Makes 1 chunk
    
    assert len(db_provider.list_documents()) == 3
    
    success = db_provider.delete_document(doc_id)
    assert success is True
    
    docs = db_provider.list_documents()
    assert len(docs) == 1
    assert docs[0]["metadata"]["parent_id"] == doc_id_keep

def test_query_metadata_filters(db_provider):
    """Test querying with metadata filters."""
    db_provider.store_document("doc1", "Red apple", {"color": "red"})
    db_provider.store_document("doc2", "Green apple", {"color": "green"})
    db_provider.store_document("doc3", "Red cherry", {"color": "red"})
    
    # Normal query gets all related texts
    results_all = db_provider.query_documents("apple", n_results=3)
    assert len(results_all) == 3
    
    # Query with filter
    results_filtered = db_provider.query_documents(
        query_text="apple", 
        n_results=3, 
        where={"color": "green"}
    )
    
    assert len(results_filtered) == 1
    assert results_filtered[0]["text"] == "Green apple"
