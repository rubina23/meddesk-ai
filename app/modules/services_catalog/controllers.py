from fastapi import APIRouter, Depends, Query, status

from app.modules.auth.dependencies import require_admin
from app.modules.services_catalog.dependencies import get_service_catalog_service
from app.modules.services_catalog.schemas import (
    ServiceCreateRequest,
    ServiceResponse,
    ServiceUpdateRequest,
)
from app.modules.services_catalog.services import ServiceCatalogService

router = APIRouter(prefix="/services", tags=["Medical Services"])


@router.get("", response_model=list[ServiceResponse], status_code=status.HTTP_200_OK)
async def list_services(
    search: str | None = Query(default=None),
    department: str | None = Query(default=None),
    service: ServiceCatalogService = Depends(get_service_catalog_service),
):
    return await service.list_services(search=search, department=department)


@router.get("/{service_id}", response_model=ServiceResponse, status_code=status.HTTP_200_OK)
async def get_service(
    service_id: int,
    service: ServiceCatalogService = Depends(get_service_catalog_service),
):
    return await service.get_service(service_id)


@router.post(
    "",
    response_model=ServiceResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
async def create_service(
    payload: ServiceCreateRequest,
    service: ServiceCatalogService = Depends(get_service_catalog_service),
):
    return await service.create_service(payload)


@router.patch(
    "/{service_id}",
    response_model=ServiceResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_admin)],
)
async def update_service(
    service_id: int,
    payload: ServiceUpdateRequest,
    service: ServiceCatalogService = Depends(get_service_catalog_service),
):
    return await service.update_service(service_id, payload)


@router.delete(
    "/{service_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
async def delete_service(
    service_id: int,
    service: ServiceCatalogService = Depends(get_service_catalog_service),
):
    await service.delete_service(service_id)
    