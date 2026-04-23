"""自动生成试题"""
import json
import re
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.schemas import GenerateRequest, QuestionOut
from app.models import Question
from app.llm import get_embedding, chat_completion
from app.vector_search import search_similar_chunks, get_random_chunks

router = APIRouter(prefix="/api", tags=["questions"])

GENERATE_PROMPT_TEMPLATE = """基于以下资料生成试题。

要求：
- 生成 {num_choice} 道单选题
- 生成 {num_short} 道简答题
- 每道题给出标准答案和解析
- 严格按以下 JSON 格式输出，不要输出其他内容

输出格式（JSON 数组）：
[
  {{
    "type": "choice",
    "question": "题目内容",
    "options": ["A. 选项1", "B. 选项2", "C. 选项3", "D. 选项4"],
    "answer": "A",
    "explanation": "解析内容"
  }},
  {{
    "type": "short_answer",
    "question": "简答题内容",
    "options": null,
    "answer": "标准答案",
    "explanation": "解析内容"
  }}
]

资料：
{context}

{topic_hint}
"""


def extract_json_array(text: str) -> list[dict]:
    """从 LLM 返回文本中提取 JSON 数组"""
    # 尝试直接解析
    text = text.strip()
    if text.startswith("["):
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

    # 尝试从 markdown 代码块中提取
    match = re.search(r"```(?:json)?\s*\n?(.*?)```", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1).strip())
        except json.JSONDecodeError:
            pass

    # 尝试找到 [ ... ] 结构
    match = re.search(r"\[.*\]", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    raise ValueError("无法从 LLM 输出解析 JSON")


@router.post("/generate_questions", response_model=list[QuestionOut])
async def generate_questions(req: GenerateRequest, db: AsyncSession = Depends(get_db)):
    """基于知识库资料自动生成试题"""
    # 1. 获取相关 chunks
    if req.topic:
        topic_emb = await get_embedding(req.topic)
        results = await search_similar_chunks(db, topic_emb, top_k=8)
        if not results:
            raise HTTPException(status_code=400, detail="知识库为空，请先上传文档")
        chunk_contents = [content for content, _ in results]
    else:
        chunk_contents = await get_random_chunks(db, limit=8)
        if not chunk_contents:
            raise HTTPException(status_code=400, detail="知识库为空，请先上传文档")

    context = "\n\n---\n\n".join(chunk_contents)
    topic_hint = f"专题方向：{req.topic}" if req.topic else ""

    # 2. 调用 LLM 生成题目
    prompt = GENERATE_PROMPT_TEMPLATE.format(
        num_choice=req.num_choice,
        num_short=req.num_short,
        context=context,
        topic_hint=topic_hint,
    )
    llm_output = await chat_completion(prompt)

    # 3. 解析 JSON
    try:
        questions_data = extract_json_array(llm_output)
    except ValueError:
        raise HTTPException(status_code=500, detail=f"试题生成格式异常，请重试。LLM输出:\n{llm_output[:500]}")

    # 4. 入库
    saved = []
    for q in questions_data:
        question_obj = Question(
            type=q.get("type", "choice"),
            question=q["question"],
            options=q.get("options"),
            answer=q["answer"],
            explanation=q.get("explanation", ""),
        )
        db.add(question_obj)
        await db.flush()
        await db.refresh(question_obj)
        saved.append(question_obj)

    await db.commit()
    return saved


@router.get("/questions", response_model=list[QuestionOut])
async def list_questions(db: AsyncSession = Depends(get_db)):
    """获取所有试题（不含答案，用于考试）"""
    result = await db.execute(select(Question).order_by(Question.created_at.desc()))
    questions = result.scalars().all()
    # 隐藏答案和解析
    for q in questions:
        q.answer = None
        q.explanation = None
    return questions


@router.get("/questions_with_answers", response_model=list[QuestionOut])
async def list_questions_with_answers(db: AsyncSession = Depends(get_db)):
    """获取所有试题（含答案，用于查看）"""
    result = await db.execute(select(Question).order_by(Question.created_at.desc()))
    return result.scalars().all()
