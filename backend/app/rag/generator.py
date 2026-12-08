from langchain_openai import ChatOpenAI
from langchain_core.documents import Document
from app.core.config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL

PROMPT_TEMPLATE = """你是一个严谨的文档问答助手。请仅根据下面提供的资料回答用户问题：
- 资料中没有答案时，直接说"根据现有资料无法回答"，不要编造；
- 回答末尾用【来源】标注依据，格式：文件名 第X页。

资料：
{context}

用户问题：{question}
"""


def get_llm() -> ChatOpenAI:
    return ChatOpenAI(
        model=DEEPSEEK_MODEL,
        api_key=DEEPSEEK_API_KEY,
        base_url=DEEPSEEK_BASE_URL,
        temperature=0.1,
        timeout=60,
        max_retries=2,
    )


def build_context(docs: list[Document]) -> str:
    parts = []
    for i, doc in enumerate(docs, start=1):
        source = doc.metadata.get("source", "未知")
        page = doc.metadata.get("page", "?")
        parts.append(f"[资料{i}]（{source} 第{page}页）\n{doc.page_content}")
    return "\n\n".join(parts)


def generate_answer(question: str, docs: list[Document]) -> str:
    prompt = PROMPT_TEMPLATE.format(
        context=build_context(docs), question=question
    )
    return get_llm().invoke(prompt).content