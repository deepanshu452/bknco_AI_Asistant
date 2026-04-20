from langchain_community.document_loaders import PyPDFLoader, DirectoryLoader
from typing import List
from langchain_core.documents import Document
from utils.config import Config

def load_pdfs(directory: str = Config.STATIC_DIR) -> List[Document]:
    """
    Load all PDFs from the specified directory using DirectoryLoader.
    """
    print(f"Loading documents from: {directory}")
    loader = DirectoryLoader(
        directory,
        glob="./*.pdf",
        loader_cls=PyPDFLoader,
        show_progress=True
    )
    return loader.load()
