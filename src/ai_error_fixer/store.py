import os
from pathlib import Path
from typing import Dict, List, Optional

from langchain_community.embeddings.huggingface import HuggingFaceEmbeddings
from langchain.schema import Document
from langchain_community.vectorstores import Chroma


class LocalVectorDB:
    _store_cache: Dict[str, Chroma] = {}

    def __init__(self, persist_directory: str = "chroma_db"):
        self.persist_directory = Path(persist_directory)
        self.collection_name = "error_fixer"
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        self.cache_key = str(self.persist_directory.resolve())
        self.embeddings = HuggingFaceEmbeddings(
            model_name=os.getenv(
                "HF_EMBEDDING_MODEL",
                "sentence-transformers/all-mpnet-base-v2",
            ),
        )

    def build_documents(self, source_files: List[dict], logs: str) -> List[Document]:
        documents: List[Document] = []

        for source in source_files:
            source_path = source.get("path", "unknown")
            language = source.get("language") or Path(source_path).suffix.lstrip(".") or "unknown"
            metadata = {
                "type": "source",
                "path": source_path,
                "language": language,
            }
            documents.append(
                Document(
                    page_content=source.get("content", ""),
                    metadata=metadata,
                )
            )

        if logs:
            documents.append(
                Document(
                    page_content=logs,
                    metadata={"type": "logs", "path": "error.log"},
                )
            )

        return documents

    def create_or_load_store(self, documents: List[Document]) -> Chroma:
        if not documents:
            raise ValueError("No source files or logs provided to build the vector store.")

        cached_store = self._store_cache.get(self.cache_key)
        if cached_store is not None:
            return cached_store

        if self._store_exists_on_disk():
            store = self.load_store()
            return store

        store = Chroma.from_documents(
            documents,
            self.embeddings,
            persist_directory=str(self.persist_directory),
            collection_name=self.collection_name,
        )
        store.persist()
        self._store_cache[self.cache_key] = store
        return store

    def load_store(self) -> Chroma:
        cached_store = self._store_cache.get(self.cache_key)
        if cached_store is not None:
            return cached_store

        if not self.persist_directory.exists() or not self._store_exists_on_disk():
            raise FileNotFoundError(
                f"Vector store not found at {self.persist_directory}. Run /ingest first."
            )

        store = Chroma(
            collection_name=self.collection_name,
            persist_directory=str(self.persist_directory),
            embedding_function=self.embeddings,
        )
        self._store_cache[self.cache_key] = store
        return store

    def _store_exists_on_disk(self) -> bool:
        if not self.persist_directory.exists():
            return False
        return any(self.persist_directory.iterdir())

    def get_retriever(self, k: int = 4):
        store = self.load_store()
        return store.as_retriever(search_kwargs={"k": k})
