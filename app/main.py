from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router

# 尝试从配置读取，如果没有则使用默认值
try:
    from app.config import settings
    api_title = settings.api_title
    api_version = settings.api_version
    cors_origins = settings.cors_origins
except ImportError:
    api_title = "航点优化API"
    api_version = "1.0.0"
    cors_origins = ["*"]

app = FastAPI(
    title=api_title,
    version=api_version,
    description="基于AI算法的无人机航点优化服务"
)

# CORS配置（允许前端跨域访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(router, prefix="/api/v1")

@app.get("/health")
async def health_check():
    """健康检查接口"""
    return {
        "status": "ok",
        "service": "wayline-optimizer",
        "version": api_version
    }

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "无人机航点优化API",
        "docs": "/docs",
        "health": "/health"
    }

# 如果直接运行此文件，也可以启动（但建议使用 run.py）
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=11451)