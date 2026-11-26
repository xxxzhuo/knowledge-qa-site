# Knowledge Q&A Site | 知识库问答系统

A local MVP for PDF-based retrieval, question generation and practice exams.  
一个基于 PDF 的本地知识库原型，支持文档检索问答、出题和练习评分。

## Stack / 技术栈

- Frontend: Vue 3, Vite, Element Plus
- API: Python 3.11, FastAPI, SQLAlchemy
- Storage and retrieval: SQLite by default; embeddings are compared with NumPy cosine similarity.
- Models: Ollama (`qwen2.5` and `nomic-embed-text`); PDF: PyMuPDF.

## Run locally / 本地启动

Install Python 3.11, Node.js and Ollama. Start Ollama and fetch the local models:

```bash
ollama pull qwen2.5
ollama pull nomic-embed-text
```

Backend (from the repository root):

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

On Windows PowerShell, activate with `.\.venv\Scripts\Activate.ps1`. The backend creates a fresh local SQLite database on startup; it does not ship a preloaded corpus. Copy `backend/.env.example` to `backend/.env` only if you need to override defaults.

Frontend (from the repository root, in another terminal):

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173 and upload a small public or synthetic PDF. The API docs are at http://localhost:8000/docs. This repository is a local prototype, not a production deployment.

## Repository layout / 目录

- `backend/app/`: parsing, retrieval, Ollama client, API routes and database models
- `frontend/src/`: upload, chat, question generation and exam views
- `backend/.env.example`: optional local configuration template

Local environments, Vite cache, configuration, uploads and database files are not tracked in the working tree.
