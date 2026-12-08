import fitz
import cv2
import numpy as np
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.core.config import CHUNK_SIZE, CHUNK_OVERLAP
from app.rag.ocr import ocr_image


def ocr_pdf_page(page) -> str:
    """把 PDF 页渲染成高清图片，再交给 OCR。"""
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2 倍放大，识别更准
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(
        pix.height, pix.width, pix.n
    )
    if pix.n == 4:
        img = img[:, :, :3]
    return ocr_image(img[:, :, ::-1])  # RGB 转 BGR


def load_pdf(path: str) -> list[Document]:
    docs = []
    with fitz.open(path) as pdf:
        for page_num, page in enumerate(pdf, start=1):
            text = page.get_text().strip()
            source_type = "text"
            if not text:  # 无文本层 → 扫描件，走 OCR
                print(f"  第 {page_num} 页无文本层，OCR 识别中...")
                text = ocr_pdf_page(page)
                source_type = "ocr"
            if not text:
                print(f"  [跳过] 第 {page_num} 页识别无结果")
                continue
            docs.append(Document(
                page_content=text,
                metadata={"source": path, "page": page_num, "source_type": source_type},
            ))
    return docs


def load_image(path: str) -> list[Document]:
    """支持直接上传图片（拍照件、截图）。用 imdecode 兼容中文路径。"""
    img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    text = ocr_image(img)
    if not text:
        return []
    return [Document(
        page_content=text,
        metadata={"source": path, "page": 1, "source_type": "ocr"},
    )]


def split_documents(docs: list[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "；", "，", " ", ""],
    )
    return splitter.split_documents(docs)