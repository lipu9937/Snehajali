from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.schema import Document
from app.config import settings
import uuid

class VectorStoreService:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(openai_api_key=settings.OPENAI_API_KEY)
        self.stores = {}  # session_id -> Chroma instance
    
    def _get_store(self, session_id: str) -> Chroma:
        if session_id not in self.stores:
            self.stores[session_id] = Chroma(
                collection_name=f"session_{session_id}",
                embedding_function=self.embeddings,
                persist_directory=f"{settings.CHROMA_PERSIST_DIR}/{session_id}"
            )
        return self.stores[session_id]
    
    def add_documents(self, session_id: str, documents: list):
        store = self._get_store(session_id)
        docs = [Document(page_content=doc["content"], metadata={"title": doc["title"], "source": doc["source"]}) for doc in documents]
        store.add_documents(docs)
        store.persist()
    
    def similarity_search(self, session_id: str, query: str, k: int = 3):
        store = self._get_store(session_id)
        results = store.similarity_search(query, k=k)
        return [{"content": doc.page_content, "metadata": doc.metadata} for doc in results]