from typing import List
from langchain_core.documents import Document
# from sentence_transformers import CrossEncoder
from flashrank import Ranker, RerankRequest

class Reranker:
    # replace this with flashrank due to latency issues
    # def __init__(self, model_name: str = "BAAI/bge-reranker-base"):
    #     self.model = CrossEncoder(model_name)

    def __init__(self, model_name: str = "ms-marco-TinyBERT-L-2-v2"):
        # FlashRank is much faster on CPU than sentence-transformers
        # TinyBERT or MiniLM-L6 are excellent high-speed options
        self.model = Ranker(model_name=model_name, cache_dir="/tmp/flashrank")


    def rerank(self, query: str, documents: List[Document], top_k: int = 5) -> List[Document]:
        # """Rerank documents using a cross-encoder model."""
        """Rerank documents using FlashRank (Fast ONNX-based reranker)."""
        if not documents:
            return []
            
        # sentence_pairs = [[query, doc.page_content] for doc in documents]
        # scores = self.model.predict(sentence_pairs)
        
        # scored_docs = sorted(zip(documents, scores), key=lambda x: x[1], reverse=True)
        # return [doc for doc, score in scored_docs[:top_k]]

        # Format for FlashRank
        passages = [
            {"id": i, "text": doc.page_content, "meta": doc.metadata} 
            for i, doc in enumerate(documents)
        ]
        
        rerank_request = RerankRequest(query=query, passages=passages)
        results = self.model.rerank(rerank_request)
        
        # Convert back to Documents
        final_docs = []
        for res in results[:top_k]:
            final_docs.append(Document(
                page_content=res['text'],
                metadata=res['meta']
            ))
            
        return final_docs

