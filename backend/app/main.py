import shutil
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.core.config import DATA_DIR, TOP_K
from app.rag.loader import load_pdf, load_image, split_documents
from app.rag.vectorstore import ingest, retrieve
from app.rag.generator import generate_answer

app = FastAPI(title="智能文档问答助手")

# 允许 Vue 开发服务器（5173 端口）跨域调用
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR.mkdir(exist_ok=True)


class AskRequest(BaseModel):
    question: str


@app.post("/upload")
def upload(file: UploadFile = File(...)):
    suffix = Path(file.filename).suffix.lower()
    if suffix not in (".pdf", ".png", ".jpg", ".jpeg"):
        raise HTTPException(400, "仅支持 pdf / png / jpg / jpeg")

    save_path = DATA_DIR / file.filename
    with save_path.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    docs = load_image(str(save_path)) if suffix != ".pdf" else load_pdf(str(save_path))
    chunks = split_documents(docs)
    n = ingest(chunks)
    return {"filename": file.filename, "pages": len(docs), "chunks": n}


@app.post("/ask")
def ask(req: AskRequest):
    docs = retrieve(req.question, TOP_K)
    if not docs:
        return {"answer": "知识库为空，请先上传文档。", "sources": []}

    answer = generate_answer(req.question, docs)
    sources = [
        {
            "source": Path(d.metadata.get("source", "")).name,
            "page": d.metadata.get("page"),
            "source_type": d.metadata.get("source_type"),
            "content": d.page_content,   # 前端展示引用原文用
        }
        for d in docs
    ]
    return {"answer": answer, "sources": sources}


@app.get("/documents")
def list_documents():
    files = [p.name for p in DATA_DIR.iterdir() if p.is_file()]
    return {"files": files}

@app.post("/ask_agent")
def ask_agent(req: AskRequest):
    from app.agent.graph import run_agent
    return {"answer": run_agent(req.question), "sources": []}