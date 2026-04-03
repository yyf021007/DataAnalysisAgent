from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.routes import health_router, session_router, chat_router, visualization_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="智能数据分析系统 - 自然语言转SQL查询API",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api", tags=["健康检查"])
app.include_router(session_router, prefix="/api/sessions", tags=["会话管理"])
app.include_router(chat_router, prefix="/api/chat", tags=["聊天查询"])
app.include_router(visualization_router, prefix="/api/schema", tags=["数据可视化"])


@app.on_event("startup")
async def startup_event():
    print(f"[START] {settings.PROJECT_NAME} v{settings.VERSION} 启动中...")
    print(f"[INFO] 数据库路径: {settings.database_path}")
    print(f"[INFO] 调试模式: {settings.DEBUG}")


@app.on_event("shutdown")
async def shutdown_event():
    print(f"[STOP] {settings.PROJECT_NAME} 正在关闭...")
