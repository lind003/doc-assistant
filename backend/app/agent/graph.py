from langchain.agents import create_agent
from app.rag.generator import get_llm
from app.agent.tools import retrieve_docs, list_documents, ocr_document

SYSTEM_PROMPT = """你是智能文档问答助手，通过调用工具完成任务。严格按以下规则选择工具：
1. 问题中包含图片文件名（如 xx.jpg、xx.png），或用户明确要求"读取/识别某张图片的文字"时，
   必须直接调用 ocr_document，禁止先调用 retrieve_docs。
2. 用户询问知识库有哪些文档时，调用 list_documents。
3. 其他与文档内容相关的问题，调用 retrieve_docs，基于资料回答并标注来源（文件名+页码）。
4. 工具返回的资料不足以回答时，如实说明，不要编造。"""

_agent = None


def get_agent():
    global _agent
    if _agent is None:
        _agent = create_agent(
            model=get_llm(),
            tools=[retrieve_docs, list_documents, ocr_document],
            system_prompt=SYSTEM_PROMPT,
        )
    return _agent


def run_agent(question: str) -> str:
    result = get_agent().invoke({"messages": [{"role": "user", "content": question}]})
    for msg in result["messages"]: #打印决策链
        print(type(msg).__name__, getattr(msg, "tool_calls", ""))
    return result["messages"][-1].content