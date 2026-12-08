import sys
from pathlib import Path
from app.core.config import DATA_DIR, TOP_K
from app.rag.loader import load_pdf, split_documents
from app.rag.vectorstore import ingest, retrieve
from app.rag.generator import generate_answer


def cmd_ingest():
    from app.rag.loader import load_image
    files = [p for p in DATA_DIR.iterdir()
             if p.suffix.lower() in (".pdf", ".png", ".jpg", ".jpeg")]
    if not files:
        print(f"请先把测试文件放到 {DATA_DIR}")
        return
    for f in files:
        print(f"正在处理：{f.name}")
        docs = load_image(str(f)) if f.suffix.lower() != ".pdf" else load_pdf(str(f))
        chunks = split_documents(docs)
        n = ingest(chunks)
        print(f"  完成：{len(docs)} 页 → {n} 个文档块已入库")


def cmd_ask(question: str):
    docs = retrieve(question, TOP_K)
    if not docs:
        print("向量库是空的，请先运行 python main.py ingest")
        return
    print(f"检索到 {len(docs)} 个相关文档块，正在生成回答...\n")
    print(generate_answer(question, docs))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法：\n  python main.py ingest\n  python main.py ask 你的问题")
    elif sys.argv[1] == "ingest":
        cmd_ingest()
    elif sys.argv[1] == "ask":
        cmd_ask(" ".join(sys.argv[2:]))