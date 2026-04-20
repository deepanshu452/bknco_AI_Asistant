from langchain_community.vectorstores import FAISS
from ingestion.embeddings import get_embeddings
from typing import List
from langchain_core.documents import Document

def create_vector_store(documents: List[Document]):
    """Create a FAISS vector store from documents."""
    embeddings = get_embeddings()
    return FAISS.from_documents(documents, embeddings)

def load_vector_store(path: str):
    """Load an existing FAISS vector store."""
    embeddings = get_embeddings()
    return FAISS.load_local(path, embeddings, allow_dangerous_deserialization=True)
