import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    LLM_MODEL = "openai/gpt-oss-120b"
    CLASSIFIER_MODEL = "llama-3.1-8b-instant"  # High speed model for routing
    EMBEDDING_MODEL = "sentence-transformers/all-mpnet-base-v2"
    # RERANKER_MODEL = "BAAI/bge-reranker-base"
    RERANKER_MODEL = "ms-marco-TinyBERT-L-2-v2" # Optimized for FlashRank
    STATIC_DIR = "static"
    DB_DIR = "db/faiss_index"

    TAVILY_API_KEY=os.getenv("TAVILY_API_KEY")
    
    # Email Config
    SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
    SENDER_EMAIL = os.getenv("SENDER_EMAIL")
    # SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
    RESEND_API_KEY = os.getenv("RESEND_API_KEY")
    OWNER_EMAIL = os.getenv("OWNER_EMAIL")
    CC_EMAIL = os.getenv("CC_EMAIL")
