from langchain_core.tools import tool
from app.core.config import DATA_DIR, TOP_K
from app.rag.vectorstore import retrieve
from app.rag.loader import load_image
from app.rag.generator import build_context


@tool
def retrieve_docs(question: str) -> str:
    """按语义检索知识库中的文档片段，用于概念解释、内容问答。
注意：如果用户要读取某个具体文件的原文，不要使用本工具，应改用 ocr_document。"""
    docs = retrieve(question, TOP_K)
    if not docs:
        return "知识库中没有检索到相关内容。"
    return build_context(docs)


@tool
def list_documents() -> str:
    """列出知识库中已有的全部文档文件名。用户询问有哪些文档/资料时使用。"""
    files = [p.name for p in DATA_DIR.iterdir() if p.is_file()]
    return "\n".join(files) if files else "知识库为空。"


@tool
def ocr_document(filename: str) -> str:
    """对知识库中指定的图片文件做 OCR，返回图中文字。只要问题中包含图片文件名（.jpg/.png），或用户要求读取图片原文，就必须使用本工具。
    filename 为文件名，不确定时可先调用 list_documents 查看。"""
    path = DATA_DIR / filename
    if not path.exists():
        return f"找不到文件：{filename}"
    if path.suffix.lower() == ".pdf":
        return "PDF 内容请改用 retrieve_docs 检索。"
    docs = load_image(str(path))
    return docs[0].page_content if docs else "未识别出文字。"