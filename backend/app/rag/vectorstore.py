from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from app.core.config import EMBEDDING_MODEL, CHROMA_DIR

_embeddings = None  # 全局只加载一次模型，避免重复占用内存


def get_embeddings() -> HuggingFaceEmbeddings:
    global _embeddings
    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
    return _embeddings


def get_vectorstore() -> Chroma:
    return Chroma(
        persist_directory=CHROMA_DIR,
        embedding_function=get_embeddings(),
    )


def ingest(chunks: list[Document]) -> int:
    """把切分好的文档块向量化并写入 Chroma。"""
    vs = get_vectorstore()
    vs.add_documents(chunks)
    return len(chunks)


def retrieve(question: str, top_k: int) -> list[Document]:
    vs = get_vectorstore()
    return vs.similarity_search(question, k=top_k)