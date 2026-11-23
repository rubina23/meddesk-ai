from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.modules.appointments.repositories import AppointmentRepository
from app.modules.appointments.services import AppointmentService
from app.modules.services_catalog.dependencies import get_service_repository
from app.modules.services_catalog.repositories import ServiceRepository


def get_appointment_repository(db: AsyncSession = Depends(get_db)) -> AppointmentRepository:
    return AppointmentRepository(db)


def get_appointment_service(
    repo: AppointmentRepository = Depends(get_appointment_repository),
    service_repo: ServiceRepository = Depends(get_service_repository),
) -> AppointmentService:
    return AppointmentService(repo, service_repo)