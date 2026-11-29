
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

import app.models_registry  # noqa: F401
from app.config import settings
from app.database import Base, engine
from app.mcp_server.server import mcp
from app.modules.agent.controllers import router as agent_router
from app.modules.appointments.controllers import router as appointments_router
from app.modules.auth.controllers import router as auth_router
from app.modules.knowledge.controllers import router as knowledge_router
from app.modules.services_catalog.controllers import router as services_router
from app.shared.exceptions import register_exception_handlers

mcp_asgi_app = mcp.streamable_http_app()


async def _init_database() -> None:
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.run_sync(Base.metadata.create_all)


@asynccontextmanager
async def app_lifespan(app: FastAPI):
    await _init_database()
    async with mcp_asgi_app.router.lifespan_context(app):
        yield


app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    lifespan=app_lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)


@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok", "service": settings.APP_NAME}


api_prefix = settings.API_V1_PREFIX.rstrip("/")
app.include_router(auth_router, prefix=api_prefix)
app.include_router(services_router, prefix=api_prefix)
app.include_router(appointments_router, prefix=api_prefix)
app.include_router(knowledge_router, prefix=api_prefix)
app.include_router(agent_router, prefix=api_prefix)

app.mount("/mcp", mcp_asgi_app)




# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware

# from app.config import settings
# from app.mcp_server.server import mcp
# from app.modules.agent.controllers import router as agent_router
# from app.modules.appointments.controllers import router as appointments_router
# from app.modules.auth.controllers import router as auth_router
# from app.modules.knowledge.controllers import router as knowledge_router
# from app.modules.services_catalog.controllers import router as services_router
# from app.shared.exceptions import register_exception_handlers

# mcp_asgi_app = mcp.streamable_http_app()

# app = FastAPI(
#     title=settings.APP_NAME,
#     version="0.1.0",
#     lifespan=mcp_asgi_app.router.lifespan_context,
# )

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# register_exception_handlers(app)


# @app.get("/health", tags=["Health"])
# async def health_check() -> dict[str, str]:
#     return {"status": "ok", "service": settings.APP_NAME}


# api_prefix = settings.API_V1_PREFIX.rstrip("/")
# app.include_router(auth_router, prefix=api_prefix)
# app.include_router(services_router, prefix=api_prefix)
# app.include_router(appointments_router, prefix=api_prefix)
# app.include_router(knowledge_router, prefix=api_prefix)
# app.include_router(agent_router, prefix=api_prefix)

# app.mount("/mcp", mcp_asgi_app)