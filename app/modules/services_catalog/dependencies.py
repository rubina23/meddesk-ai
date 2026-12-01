from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.modules.services_catalog.repositories import ServiceRepository
from app.modules.services_catalog.services import ServiceCatalogService


def get_service_repository(db: AsyncSession = Depends(get_db)) -> ServiceRepository:
    return ServiceRepository(db)


def get_service_catalog_service(
    repo: ServiceRepository = Depends(get_service_repository),
) -> ServiceCatalogService:
    return ServiceCatalogService(repo)
