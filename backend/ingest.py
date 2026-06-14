"""Data ingestion for enterprise RAG."""
import os
import json
import csv
from typing import List
from langchain_community.document_loaders import PyMuPDFLoader, CSVLoader
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceBgeEmbeddings
from langchain_community.vectorstores import Chroma
import chromadb
from backend.config import settings

# Embedding model
embeddings = HuggingFaceBgeEmbeddings(
    model_name=settings.embedding_model,
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

def load_pdfs() -> List[Document]:
    docs = []
    dir_path = settings.pdf_dir
    for fname in os.listdir(dir_path):
        if not fname.endswith(".pdf"):
            continue
        loader = PyMuPDFLoader(os.path.join(dir_path, fname))
        raw_docs = loader.load()
        for doc in raw_docs:
            # Assign metadata from filename
            if "finance" in fname:
                doc.metadata["department"] = "finance"
                doc.metadata["classification"] = "internal"
            elif "engineering" in fname:
                doc.metadata["department"] = "engineering"
                doc.metadata["classification"] = "internal"
            elif "compliance" in fname:
                doc.metadata["department"] = "legal"
                doc.metadata["classification"] = "restricted"
        docs.extend(raw_docs)
    return docs

def load_csvs() -> List[Document]:
    docs = []
    dir_path = settings.csv_dir
    for fname in os.listdir(dir_path):
        if not fname.endswith(".csv"):
            continue
        loader = CSVLoader(os.path.join(dir_path, fname), encoding="utf-8")
        raw = loader.load()
        for doc in raw:
            if "sales" in fname:
                doc.metadata["department"] = "finance"
                doc.metadata["classification"] = "internal"
            elif "employees" in fname:
                doc.metadata["department"] = "all"
                doc.metadata["classification"] = "public"
        docs.extend(raw)
    return docs

def load_json_logs() -> List[Document]:
    docs = []
    dir_path = settings.logs_dir
    for fname in os.listdir(dir_path):
        if not fname.endswith(".json"):
            continue
        with open(os.path.join(dir_path, fname)) as f:
            logs = json.load(f)
        for entry in logs:
            text = json.dumps(entry)
            doc = Document(
                page_content=text,
                metadata={
                    "source": fname,
                    "department": "all",
                    "classification": "restricted"
                }
            )
            docs.append(doc)
    return docs

def main():
    print("📥 Loading documents...")
    all_docs = load_pdfs() + load_csvs() + load_json_logs()

    # Split into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap
    )
    chunks = splitter.split_documents(all_docs)
    print(f"🔹 Created {len(chunks)} chunks.")

    # Initialize ChromaDB persistent client
    client = chromadb.PersistentClient(path=settings.vector_db_path)
    # Create or update collection
    Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=settings.vector_db_path,
        client=client,
        collection_name="enterprise_docs"
    )
    print("✅ Ingestion complete. Vector store updated.")

if __name__ == "__main__":
    main()