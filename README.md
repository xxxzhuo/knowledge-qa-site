# 知识库问答系统 MVP

基于 PDF 文档的智能知识库问答、自动出题与在线考试系统。

## 技术栈

| 层 | 技术 |
|---|---|
| 前端 | Vue3 + Element Plus |
| 后端 | FastAPI |
| 向量库 | pgvector（PostgreSQL 扩展）|
| 数据库 | PostgreSQL |
| 模型 | Ollama + qwen2.5 |
| 文档解析 | PyMuPDF |

## 功能

- ✅ PDF 文档上传、解析、分块、向量化
- ✅ RAG 知识库问答（基于文档内容回答）
- ✅ 自动生成试题（单选题 + 简答题）
- ✅ 在线考试与自动评分

## 前置要求

1. **PostgreSQL** 已安装并启用 `pgvector` 扩展
2. **Ollama** 已安装并运行
3. **Node.js** >= 18
4. **Python** >= 3.11

## 快速开始

### 1. 数据库准备

```bash
# 创建数据库
createdb kb_qa

# 进入 psql 启用扩展
psql kb_qa -c "CREATE EXTENSION IF NOT EXISTS vector;"
psql kb_qa -c "CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\";"
```

### 2. Ollama 模型准备

```bash
# 拉取 LLM 模型
ollama pull qwen2.5

# 拉取 embedding 模型
ollama pull nomic-embed-text
```

### 3. 启动后端

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 编辑 .env 配置数据库连接等（按需修改）

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 启动前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 5. 访问系统

打开浏览器访问 http://localhost:5173

## 项目结构

```
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI 入口
│   │   ├── config.py        # 配置
│   │   ├── database.py      # 数据库连接
│   │   ├── models.py        # SQLAlchemy 模型
│   │   ├── schemas.py       # Pydantic 模型
│   │   ├── llm.py           # Ollama 客户端
│   │   ├── parser.py        # PDF 解析与分块
│   │   └── routers/
│   │       ├── documents.py  # 文档上传管理
│   │       ├── chat.py       # RAG 问答
│   │       ├── questions.py  # 试题生成
│   │       └── exam.py       # 考试评分
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── main.js
│   │   ├── App.vue
│   │   ├── api.js
│   │   ├── router.js
│   │   └── views/
│   │       ├── UploadPage.vue    # 上传资料
│   │       ├── ChatPage.vue      # 知识问答
│   │       ├── GeneratePage.vue  # 生成试题
│   │       └── ExamPage.vue      # 在线考试
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
└── README.md
```

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/upload | 上传 PDF 文档 |
| GET | /api/documents | 获取文档列表 |
| DELETE | /api/documents/{id} | 删除文档 |
| POST | /api/chat | RAG 问答 |
| POST | /api/generate_questions | 生成试题 |
| GET | /api/questions | 获取试题（隐藏答案）|
| GET | /api/questions_with_answers | 获取试题（含答案）|
| POST | /api/submit_exam | 提交考试 |

## .env 配置说明

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/kb_qa
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5
EMBEDDING_MODEL=nomic-embed-text
UPLOAD_DIR=./uploads
CHUNK_SIZE=800
CHUNK_OVERLAP=100
```
