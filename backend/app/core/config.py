import os

os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com") 
os.environ.setdefault("FLAGS_use_mkldnn", "false") # 新增：oneDNN 兼容问题
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent.parent  # backend/

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-chat"

EMBEDDING_MODEL = "BAAI/bge-m3"          # 首次运行自动下载约 2GB
CHROMA_DIR = str(BASE_DIR / "chroma_db") # 向量库落盘位置
DATA_DIR = BASE_DIR / "data"             # 放测试 PDF 的目录

CHUNK_SIZE = 400      # 每块约 400 字
CHUNK_OVERLAP = 80    # 块之间重叠 80 字
TOP_K = 5             # 检索返回前 5 块