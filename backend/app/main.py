from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.database import init_db
from app.routers import documents, chat, questions, exam


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时初始化数据库
    await init_db()
    yield


app = FastAPI(title="知识库问答系统", version="1.0.0", lifespan=lifespan)

# CORS 配置 - 允许前端访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(documents.router)
app.include_router(chat.router)
app.include_router(questions.router)
app.include_router(exam.router)


@app.get("/")
async def root():
    return {"message": "知识库问答系统 API", "version": "1.0.0"}
