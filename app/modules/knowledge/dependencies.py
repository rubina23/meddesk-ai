from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.integrations.embeddings.client import EmbeddingClient
from app.modules.knowledge.repositories import KnowledgeRepository
from app.modules.knowledge.services import KnowledgeService


def get_knowledge_repository(db: AsyncSession = Depends(get_db)) -> KnowledgeRepository:
    return KnowledgeRepository(db)


def get_knowledge_service(
    repo: KnowledgeRepository = Depends(get_knowledge_repository),
) -> KnowledgeService:
    return KnowledgeService(repository=repo, embedding_client=EmbeddingClient())
