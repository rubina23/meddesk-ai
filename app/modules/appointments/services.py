from app.modules.appointments.models import Appointment
from app.modules.appointments.repositories import AppointmentRepository
from app.modules.appointments.schemas import AppointmentCreateRequest, AppointmentUpdateRequest
from app.modules.services_catalog.repositories import ServiceRepository
from app.shared.exceptions import NotFoundError


class AppointmentService:
    def __init__(
        self,
        repository: AppointmentRepository,
        service_repository: ServiceRepository,
    ) -> None:
        self.repository = repository
        self.service_repository = service_repository

    async def list_appointments(
        self,
        patient_name: str | None = None,
        status: str | None = None,
    ) -> list[Appointment]:
        return await self.repository.list_appointments(patient_name=patient_name, status=status)

    async def get_appointment(self, appointment_id: int) -> Appointment:
        appt = await self.repository.get_by_id(appointment_id)
        if appt is None:
            raise NotFoundError(f"Appointment with id {appointment_id} not found.")
        return appt

    async def create_appointment(self, payload: AppointmentCreateRequest) -> Appointment:
        service = await self.service_repository.get_by_id(payload.service_id)
        if service is None:
            raise NotFoundError(f"Medical service with id {payload.service_id} not found.")
        return await self.repository.create(payload)

    async def update_appointment(
        self,
        appointment_id: int,
        payload: AppointmentUpdateRequest,
    ) -> Appointment:
        appt = await self.get_appointment(appointment_id)
        return await self.repository.update(appt, payload)

    async def delete_appointment(self, appointment_id: int) -> None:
        appt = await self.get_appointment(appointment_id)
        await self.repository.delete(appt)
        