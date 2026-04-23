"""在线考试与评分"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Question, ExamRecord
from app.schemas import ExamSubmit, ExamResult
from app.llm import chat_completion

router = APIRouter(prefix="/api", tags=["exam"])

GRADE_PROMPT = """你是一位严格的阅卷老师。请对比标准答案和学生答案进行评分。

标准答案：
{answer}

学生答案：
{student_answer}

请给出 0-10 分的评分，并简要说明理由。
请严格按以下 JSON 格式输出：
{{"score": 8, "reason": "理由说明"}}
"""


@router.post("/submit_exam", response_model=ExamResult)
async def submit_exam(req: ExamSubmit, db: AsyncSession = Depends(get_db)):
    """提交考试答案并自动评分"""
    if not req.answers:
        raise HTTPException(status_code=400, detail="答案不能为空")

    total_score = 0.0
    total_possible = 0.0
    detail = []

    for item in req.answers:
        question = await db.get(Question, item.question_id)
        if not question:
            continue

        if question.type == "choice":
            # 客观题：精确匹配
            total_possible += 10
            correct = item.user_answer.strip().upper() == question.answer.strip().upper()
            score = 10.0 if correct else 0.0
            total_score += score
            detail.append({
                "question_id": str(question.id),
                "question": question.question,
                "type": "choice",
                "user_answer": item.user_answer,
                "correct_answer": question.answer,
                "score": score,
                "total": 10,
                "reason": "回答正确" if correct else "回答错误",
            })
        else:
            # 简答题：LLM 评分
            total_possible += 10
            import json, re
            prompt = GRADE_PROMPT.format(
                answer=question.answer,
                student_answer=item.user_answer,
            )
            llm_output = await chat_completion(prompt)

            # 解析评分
            try:
                # 尝试提取 JSON
                match = re.search(r"\{.*\}", llm_output, re.DOTALL)
                if match:
                    grade_data = json.loads(match.group(0))
                else:
                    grade_data = json.loads(llm_output)
                score = min(10, max(0, float(grade_data.get("score", 0))))
                reason = grade_data.get("reason", "")
            except (json.JSONDecodeError, ValueError):
                score = 5.0
                reason = "评分解析异常，给予中间分"

            total_score += score
            detail.append({
                "question_id": str(question.id),
                "question": question.question,
                "type": "short_answer",
                "user_answer": item.user_answer,
                "correct_answer": question.answer,
                "score": score,
                "total": 10,
                "reason": reason,
            })

    # 保存考试记录
    record = ExamRecord(
        score=total_score,
        total=total_possible,
        detail=detail,
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)

    return record
