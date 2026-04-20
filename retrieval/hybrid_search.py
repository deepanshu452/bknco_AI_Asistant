import os
from typing import List
from langchain_core.documents import Document
from langchain_community.retrievers import BM25Retriever
from retrieval.vector_store import create_vector_store
from ingestion.loader import load_pdfs
from ingestion.chunking import split_documents
from retrieval.vector_store import create_vector_store, load_vector_store
from utils.config import Config

class HybridSearchEngine:
    def __init__(self, static_dir: str = Config.STATIC_DIR):
        # Load and Split documents (Needed for BM25)
        raw_docs = load_pdfs(static_dir)
        self.chunks = split_documents(raw_docs)
        
        # Setting up Vector Store
        if os.path.exists(Config.DB_DIR):
            print(f"LOADING EXISTING VECTOR STORE FROM {Config.DB_DIR}")
            self.vector_store = load_vector_store(Config.DB_DIR)
        else:
            print(f"CREATING NEW VECTOR STORE AT {Config.DB_DIR}")
            self.vector_store = create_vector_store(self.chunks)
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(Config.DB_DIR), exist_ok=True)
            self.vector_store.save_local(Config.DB_DIR)
        
        # Setup BM25 (Fast enough to recreate)
        self.bm25_retriever = BM25Retriever.from_documents(self.chunks)
        self.bm25_retriever.k = 10

    def search(self, query: str) -> List[Document]:
        """Combine BM25 and Vector search results."""
        # BM25 Search
        bm25_docs = self.bm25_retriever.invoke(query)
        
        # Vector Search
        vector_docs = self.vector_store.similarity_search(query, k=6)
        
        # Merge Unique Results
        merged_docs = []
        seen_content = set()
        for doc in bm25_docs + vector_docs:
            if doc.page_content not in seen_content:
                merged_docs.append(doc)
                seen_content.add(doc.page_content)
        
        return merged_docs
