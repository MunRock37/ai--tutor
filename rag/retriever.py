import os
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv

load_dotenv()

def retrieve(query: str, k: int = 4) -> list[dict]:
    """
    Returns top-k chunks most semantically similar to query.
    Each dict: { "content": str, "source": str, "score": float }
    """
    index_path = os.environ.get("FAISS_INDEX_PATH", "rag/faiss_index")
    embed_model_name = os.environ.get("EMBED_MODEL", "all-MiniLM-L6-v2")
    
    embeddings = HuggingFaceEmbeddings(model_name=embed_model_name)
    
    if not os.path.exists(index_path):
        raise RuntimeError(f"FAISS index not found at '{index_path}'. Please run 'python -m rag.ingest' first.")
        
    # allow_dangerous_deserialization is required for local FAISS loading in recent LangChain versions
    vectorstore = FAISS.load_local(index_path, embeddings, allow_dangerous_deserialization=True)
    
    k_env = int(os.environ.get("TOP_K_CHUNKS", k))
    
    results = vectorstore.similarity_search_with_score(query, k=k_env)
    
    output = []
    for doc, score in results:
        output.append({
            "content": doc.page_content,
            "source": doc.metadata.get("source", "unknown"),
            "score": float(score)
        })
        
    return output
