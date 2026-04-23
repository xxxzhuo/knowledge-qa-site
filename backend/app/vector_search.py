"""向量相似度检索工具（SQLite 版，纯 Python 计算余弦相似度）"""
import json
import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Chunk


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """计算余弦相似度"""
    a = np.array(a, dtype=np.float32)
    b = np.array(b, dtype=np.float32)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))


async def search_similar_chunks(
    db: AsyncSession,
    query_embedding: list[float],
    top_k: int = 5,
) -> list[tuple[str, float]]:
    """
    在 SQLite 中检索最相似的 chunks
    返回 [(content, similarity), ...]
    """
    result = await db.execute(select(Chunk.content, Chunk.embedding))
    rows = result.fetchall()

    if not rows:
        return []

    scored = []
    for content, emb_json in rows:
        if not emb_json:
            continue
        emb = json.loads(emb_json)
        sim = cosine_similarity(query_embedding, emb)
        scored.append((content, sim))

    # 按相似度降序排列
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_k]


async def get_random_chunks(db: AsyncSession, limit: int = 8) -> list[str]:
    """随机获取一些 chunks 的内容"""
    result = await db.execute(select(Chunk.content))
    rows = result.fetchall()
    if not rows:
        return []
    import random
    contents = [r[0] for r in rows]
    random.shuffle(contents)
    return contents[:limit]
