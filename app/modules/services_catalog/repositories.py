from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.services_catalog.models import MedicalService
from app.modules.services_catalog.schemas import ServiceCreateRequest, ServiceUpdateRequest


class ServiceRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, service_id: int) -> MedicalService | None:
        stmt = select(MedicalService).where(MedicalService.id == service_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_code(self, code: str) -> MedicalService | None:
        stmt = select(MedicalService).where(MedicalService.code == code.upper().strip())
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_services(
        self,
        search: str | None = None,
        department: str | None = None,
    ) -> list[MedicalService]:
        stmt = select(MedicalService).order_by(MedicalService.id.asc())

        if department:
            stmt = stmt.where(MedicalService.department.ilike(f"%{department.strip()}%"))

        if search:
            term = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    MedicalService.name.ilike(term),
                    MedicalService.code.ilike(term),
                    MedicalService.description.ilike(term),
                )
            )

        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create(self, payload: ServiceCreateRequest) -> MedicalService:
        service = MedicalService(
            code=payload.code.upper().strip(),
            name=payload.name.strip(),
            department=payload.department.strip(),
            description=payload.description.strip(),
            price=payload.price,
            turnaround_hours=payload.turnaround_hours,
        )
        self.db.add(service)
        await self.db.commit()
        await self.db.refresh(service)
        return service

    async def update(self, service: MedicalService, payload: ServiceUpdateRequest) -> MedicalService:
        updates = payload.model_dump(exclude_unset=True)
        for field, value in updates.items():
            if isinstance(value, str):
                value = value.strip()
            setattr(service, field, value)

        await self.db.commit()
        await self.db.refresh(service)
        return service

    async def delete(self, service: MedicalService) -> None:
        await self.db.delete(service)
        await self.db.commit()
        