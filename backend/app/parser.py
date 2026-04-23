"""PDF 文档解析与分块"""
import fitz  # PyMuPDF
from app.config import settings


def extract_text_from_pdf(file_path: str) -> str:
    """从 PDF 中提取全部文本"""
    doc = fitz.open(file_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text


def split_text(text: str, chunk_size: int = None, overlap: int = None) -> list[str]:
    """
    简单按字符数分块，支持重叠
    """
    chunk_size = chunk_size or settings.CHUNK_SIZE
    overlap = overlap or settings.CHUNK_OVERLAP

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        # 去除空白块
        if chunk.strip():
            chunks.append(chunk.strip())
        start = end - overlap
    return chunks
