import os
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv

def main():
    load_dotenv()
    
    # 1. Load documents
    print("Loading documents...")
    loader = DirectoryLoader('data/documents', glob="**/*.txt", loader_cls=TextLoader)
    documents = loader.load()
    
    # 2. Split into chunks
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    docs = text_splitter.split_documents(documents)
    
    # Update metadata to have cleaner source names
    for doc in docs:
        doc.metadata['source'] = os.path.basename(doc.metadata['source'])
        
    # 3. Generate embeddings
    embed_model_name = os.environ.get("EMBED_MODEL", "all-MiniLM-L6-v2")
    print(f"Generating embeddings using {embed_model_name}...")
    embeddings = HuggingFaceEmbeddings(model_name=embed_model_name)
    
    # 4. Build FAISS index
    print(f"Building FAISS index for {len(docs)} chunks from {len(documents)} documents...")
    vectorstore = FAISS.from_documents(docs, embeddings)
    
    # 5. Save index
    index_path = os.environ.get("FAISS_INDEX_PATH", "rag/faiss_index")
    os.makedirs(os.path.dirname(index_path), exist_ok=True)
    vectorstore.save_local(index_path)
    
    # 6. Summary
    print(f"Index successfully saved to {index_path}")

if __name__ == "__main__":
    main()
