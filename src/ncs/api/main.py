from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from ncs.api.routes import router
from ncs.core.logging import configure_logging
from ncs.core.config import get_settings

settings = get_settings()
configure_logging(settings.log_level)

app = FastAPI(title="National Cyber Shield & Recovery", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("ncs.api.main:app", host=settings.api_host, port=settings.api_port, reload=True)
