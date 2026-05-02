import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from api.routes.documents import router as documents_router
from api.routes.qa import router as qa_router
from api.middleware.cors import setup_cors

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app() -> FastAPI:
    """创建FastAPI应用实例"""
    app = FastAPI(
        title="Document Assistant API",
        version="1.0.0",
        description="智能文档处理系统 API"
    )

    setup_cors(app)

    app.include_router(documents_router)
    app.include_router(qa_router)

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error", "success": False}
        )

    @app.get("/")
    async def root():
        return {
            "message": "Document Assistant API is running",
            "docs_url": "/docs",
            "health_url": "/api/health"
        }

    return app

app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)