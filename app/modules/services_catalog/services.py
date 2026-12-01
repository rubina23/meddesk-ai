from app.modules.services_catalog.models import MedicalService
from app.modules.services_catalog.repositories import ServiceRepository
from app.modules.services_catalog.schemas import ServiceCreateRequest, ServiceUpdateRequest
from app.shared.exceptions import ConflictError, NotFoundError


class ServiceCatalogService:
    def __init__(self, repository: ServiceRepository) -> None:
        self.repository = repository

    async def list_services(
        self,
        search: str | None = None,
        department: str | None = None,
    ) -> list[MedicalService]:
        return await self.repository.list_services(search=search, department=department)

    async def get_service(self, service_id: int) -> MedicalService:
        service = await self.repository.get_by_id(service_id)
        if service is None:
            raise NotFoundError(f"Medical service with id {service_id} not found.")
        return service

    async def create_service(self, payload: ServiceCreateRequest) -> MedicalService:
        existing = await self.repository.get_by_code(payload.code)
        if existing is not None:
            raise ConflictError(f"Service code '{payload.code.upper()}' already exists.")
        return await self.repository.create(payload)

    async def update_service(self, service_id: int, payload: ServiceUpdateRequest) -> MedicalService:
        service = await self.get_service(service_id)
        return await self.repository.update(service, payload)

    async def delete_service(self, service_id: int) -> None:
        service = await self.get_service(service_id)
        await self.repository.delete(service)
        