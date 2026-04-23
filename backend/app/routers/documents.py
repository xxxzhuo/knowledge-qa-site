"""文档上传与管理"""
import uuid
import shutil
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.config import settings
from app.models import Document, Chunk
from app.schemas import DocumentOut
from app.parser import extract_text_from_pdf, split_text
from app.llm import get_embeddings_batch

router = APIRouter(prefix="/api", tags=["documents"])


@router.post("/upload", response_model=DocumentOut)
async def upload_document(file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    """上传 PDF 文档，解析、分块、向量化"""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="仅支持 PDF 文件")

    # 1. 保存文件
    file_id = str(uuid.uuid4())
    upload_dir = Path(settings.UPLOAD_DIR)
    file_path = upload_dir / f"{file_id}.pdf"
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # 2. 解析文本
    text = extract_text_from_pdf(str(file_path))
    if not text.strip():
        raise HTTPException(status_code=400, detail="PDF 中未提取到文本内容")

    # 3. 分块
    chunks = split_text(text)

    # 4. 保存 document 记录
    doc = Document(name=file.filename, file_path=str(file_path))
    db.add(doc)
    await db.flush()

    # 5. 批量向量化（分批处理，每批 20 条）
    import json
    batch_size = 20
    for i in range(0, len(chunks), batch_size):
        batch_texts = chunks[i : i + batch_size]
        embeddings = await get_embeddings_batch(batch_texts)
        for text_chunk, emb in zip(batch_texts, embeddings):
            chunk_obj = Chunk(
                document_id=doc.id,
                content=text_chunk,
                embedding=json.dumps(emb),  # 序列化为 JSON 字符串
            )
            db.add(chunk_obj)

    await db.commit()
    await db.refresh(doc)
    return doc


@router.get("/documents", response_model=list[DocumentOut])
async def list_documents(db: AsyncSession = Depends(get_db)):
    """列出所有已上传的文档"""
    result = await db.execute(select(Document).order_by(Document.created_at.desc()))
    return result.scalars().all()


@router.delete("/documents/{doc_id}")
async def delete_document(doc_id: str, db: AsyncSession = Depends(get_db)):
    """删除文档及其所有分块"""
    doc = await db.get(Document, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")

    # 删除文件
    file_path = Path(doc.file_path)
    if file_path.exists():
        file_path.unlink()

    await db.delete(doc)
    await db.commit()
    return {"message": "删除成功"}
