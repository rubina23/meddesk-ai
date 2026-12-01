import asyncio
from datetime import UTC, datetime, timedelta

from sqlalchemy import select

from app.database import SessionLocal
from app.modules.appointments.models import Appointment
from app.modules.auth.models import User
from app.modules.services_catalog.models import MedicalService
from app.shared.security import hash_password


async def seed_data() -> None:
    async with SessionLocal() as db:
        # 1. Seed users (admin & staff)
        users_to_seed = [
            {
                "full_name": "Dr. Farhana Rahman",
                "email": "admin@meddesk.local",
                "password": "AdminPass123!",
                "role": "admin",
            },
            {
                "full_name": "Tanvir Ahmed",
                "email": "staff@meddesk.local",
                "password": "StaffPass123!",
                "role": "staff",
            },
        ]
        for u in users_to_seed:
            existing_user = (
                await db.execute(select(User).where(User.email == u["email"]))
            ).scalar_one_or_none()
            if existing_user is None:
                db.add(
                    User(
                        full_name=u["full_name"],
                        email=u["email"],
                        hashed_password=hash_password(u["password"]),
                        role=u["role"],
                    )
                )
        await db.flush()

        # 2. Seed medical services
        services_to_seed = [
            {
                "code": "LAB-CBC",
                "name": "Complete Blood Count (CBC)",
                "department": "Pathology",
                "description": "Evaluates red blood cells, white blood cells, hemoglobin, and platelets.",
                "price": 650.0,
                "turnaround_hours": 6,
            },
            {
                "code": "LAB-HBA1C",
                "name": "HbA1c (Glycated Hemoglobin)",
                "department": "Biochemistry",
                "description": "Measures average blood glucose levels over the past 2 to 3 months.",
                "price": 1200.0,
                "turnaround_hours": 12,
            },
            {
                "code": "IMG-CXR",
                "name": "Chest X-Ray (PA View)",
                "department": "Radiology",
                "description": "Standard digital chest radiograph for lung, airway, and heart screening.",
                "price": 800.0,
                "turnaround_hours": 4,
            },
            {
                "code": "CON-GEN",
                "name": "General Physician Consultation",
                "department": "Outpatient",
                "description": "Initial clinical evaluation, symptom review, and diagnostic guidance.",
                "price": 700.0,
                "turnaround_hours": 1,
            },
        ]

        service_map: dict[str, MedicalService] = {}
        for s in services_to_seed:
            existing_svc = (
                await db.execute(select(MedicalService).where(MedicalService.code == s["code"]))
            ).scalar_one_or_none()
            if existing_svc is None:
                svc = MedicalService(**s)
                db.add(svc)
                await db.flush()
                service_map[s["code"]] = svc
            else:
                service_map[s["code"]] = existing_svc

        # 3. Seed appointments
        existing_appts = (await db.execute(select(Appointment))).scalars().all()
        if not existing_appts:
            now = datetime.now(UTC)
            appts_to_seed = [
                {
                    "patient_name": "Nusrat Jahan",
                    "phone": "+8801711000111",
                    "service_id": service_map["LAB-CBC"].id,
                    "scheduled_for": now + timedelta(hours=3),
                    "status": "scheduled",
                    "notes": "Morning fasting sample requested.",
                },
                {
                    "patient_name": "Kamrul Hasan",
                    "phone": "+8801811000222",
                    "service_id": service_map["LAB-HBA1C"].id,
                    "scheduled_for": now + timedelta(days=1, hours=2),
                    "status": "scheduled",
                    "notes": "Follow-up diabetes check.",
                },
                {
                    "patient_name": "Sabina Yasmin",
                    "phone": "+8801911000333",
                    "service_id": service_map["IMG-CXR"].id,
                    "scheduled_for": now + timedelta(hours=5),
                    "status": "completed",
                    "notes": "Report handed over at front desk.",
                },
            ]
            for appt in appts_to_seed:
                db.add(Appointment(**appt))

        await db.commit()
        print("Seed completed successfully.")


if __name__ == "__main__":
    asyncio.run(seed_data())
    