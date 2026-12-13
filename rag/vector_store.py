from pathlib import Path

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings





 

from langchain_groq import ChatGroq



from config import (
    OLLAMA_BASE_URL,
    OLLAMA_EMBEDDING_MODEL
)


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# ChromaDB storage directory
CHROMA_PATH = BASE_DIR / "chroma_db"

# Collection name
COLLECTION_NAME = "hr_documents"


# Initialize embedding model
embeddings = OllamaEmbeddings(
    model=OLLAMA_EMBEDDING_MODEL,
    base_url=OLLAMA_BASE_URL
)


# Create or load ChromaDB
def get_vector_store():

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_PATH)
    )

    return vector_store
