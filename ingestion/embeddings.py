from langchain_huggingface import HuggingFaceEmbeddings

def get_embeddings(model_name: str = "sentence-transformers/all-mpnet-base-v2"):
    """Initialize and return the embedding model."""
    return HuggingFaceEmbeddings(model_name=model_name)
