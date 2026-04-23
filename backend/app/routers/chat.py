"""RAG 问答"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas import ChatRequest, ChatResponse
from app.llm import get_embedding, chat_completion
from app.vector_search import search_similar_chunks

router = APIRouter(prefix="/api", tags=["chat"])

SYSTEM_PROMPT = "你是专业知识库助手。请严格基于提供的资料回答用户问题。如果资料中没有相关信息，请明确告知。"

RAG_PROMPT_TEMPLATE = """请基于以下资料回答问题。

资料：
{context}

问题：
{question}

请严格基于以上资料回答，不要编造信息。如果资料中没有足够信息，请说明。"""


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, db: AsyncSession = Depends(get_db)):
    """RAG 问答：向量检索 + LLM 生成"""
    # 1. 获取问题向量
    question_embedding = await get_embedding(req.question)

    # 2. 余弦相似度检索 top 5
    results = await search_similar_chunks(db, question_embedding, top_k=5)

    if not results:
        return ChatResponse(answer="知识库中暂无相关资料，请先上传文档。", sources=[])

    # 3. 拼接上下文
    context_parts = []
    sources = []
    for content, sim in results:
        context_parts.append(content)
        sources.append(content[:80] + "...")

    context = "\n\n---\n\n".join(context_parts)

    # 4. 调用 LLM
    prompt = RAG_PROMPT_TEMPLATE.format(context=context, question=req.question)
    answer = await chat_completion(prompt, system=SYSTEM_PROMPT)

    return ChatResponse(answer=answer, sources=sources)
