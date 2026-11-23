from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.appointments.models import Appointment
from app.modules.appointments.schemas import AppointmentCreateRequest, AppointmentUpdateRequest


class AppointmentRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, appointment_id: int) -> Appointment | None:
        stmt = select(Appointment).where(Appointment.id == appointment_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_appointments(
        self,
        patient_name: str | None = None,
        status: str | None = None,
    ) -> list[Appointment]:
        stmt = select(Appointment).order_by(Appointment.scheduled_for.asc())

        if patient_name:
            stmt = stmt.where(Appointment.patient_name.ilike(f"%{patient_name.strip()}%"))

        if status:
            stmt = stmt.where(Appointment.status == status.strip().lower())

        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create(self, payload: AppointmentCreateRequest) -> Appointment:
        appt = Appointment(
            patient_name=payload.patient_name.strip(),
            phone=payload.phone.strip(),
            service_id=payload.service_id,
            scheduled_for=payload.scheduled_for,
            status=payload.status,
            notes=payload.notes.strip() if payload.notes else None,
        )
        self.db.add(appt)
        await self.db.commit()
        await self.db.refresh(appt)
        return appt

    async def update(
        self,
        appointment: Appointment,
        payload: AppointmentUpdateRequest,
    ) -> Appointment:
        updates = payload.model_dump(exclude_unset=True)
        for field, value in updates.items():
            if isinstance(value, str):
                value = value.strip()
            setattr(appointment, field, value)

        await self.db.commit()
        await self.db.refresh(appointment)
        return appointment

    async def delete(self, appointment: Appointment) -> None:
        await self.db.delete(appointment)
        await self.db.commit()