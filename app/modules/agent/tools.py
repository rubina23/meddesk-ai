import json
from typing import Any

from app.modules.appointments.repositories import AppointmentRepository
from app.modules.services_catalog.repositories import ServiceRepository

AGENT_TOOLS_SCHEMA: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "search_medical_services",
            "description": (
                "Search clinic tests, consultations, or diagnostic services in the database "
                "by keyword/code and/or department to get price and turnaround hours."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "search": {
                        "type": ["string", "null"],
                        "description": "Optional search keyword such as CBC, HbA1c, X-Ray, or consultation. Omit or pass null to list all.",
                    },
                    "department": {
                        "type": ["string", "null"],
                        "description": "Optional department name such as Pathology, Biochemistry, Radiology, or Outpatient. Omit or pass null to list all.",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_appointments",
            "description": (
                "Look up scheduled, completed, or cancelled patient appointments in the database "
                "by patient name or status."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "patient_name": {
                        "type": ["string", "null"],
                        "description": "Optional partial or full patient name. Omit or pass null to list all.",
                    },
                    "status": {
                        "type": ["string", "null"],
                        "description": "Optional appointment status: scheduled, completed, or cancelled. Omit or pass null to list all.",
                    },
                },
                "required": [],
            },
        },
    },
]


class AgentToolExecutor:
    def __init__(
        self,
        service_repo: ServiceRepository,
        appointment_repo: AppointmentRepository,
    ) -> None:
        self.service_repo = service_repo
        self.appointment_repo = appointment_repo

    async def execute_tool(self, name: str, raw_args: str | dict[str, Any]) -> tuple[str, str]:
        if isinstance(raw_args, str):
            args = json.loads(raw_args) if raw_args.strip() else {}
        else:
            args = raw_args or {}

        if name == "search_medical_services":
            rows = await self.service_repo.list_services(
                search=args.get("search") or None,
                department=args.get("department") or None,
            )
            items = [
                {
                    "id": r.id,
                    "code": r.code,
                    "name": r.name,
                    "department": r.department,
                    # "price": r.price,
                    "price": f"BDT {r.price}",
                    "turnaround_hours": r.turnaround_hours,
                }
                for r in rows
            ]
            payload = json.dumps({"count": len(items), "services": items})
            summary = f"Found {len(items)} service(s)"
            return payload, summary

        if name == "lookup_appointments":
            rows = await self.appointment_repo.list_appointments(
                patient_name=args.get("patient_name") or None,
                status=args.get("status") or None,
            )
            items = [
                {
                    "id": r.id,
                    "patient_name": r.patient_name,
                    "phone": r.phone,
                    "service_id": r.service_id,
                    "scheduled_for": r.scheduled_for.isoformat(),
                    "status": r.status,
                    "notes": r.notes,
                }
                for r in rows
            ]
            payload = json.dumps({"count": len(items), "appointments": items})
            summary = f"Found {len(items)} appointment(s)"
            return payload, summary

        error_payload = json.dumps({"error": f"Unknown tool '{name}'."})
        return error_payload, f"Unknown tool '{name}'"




# import json
# from typing import Any

# from app.modules.appointments.repositories import AppointmentRepository
# from app.modules.services_catalog.repositories import ServiceRepository

# AGENT_TOOLS_SCHEMA: list[dict[str, Any]] = [
#     {
#         "type": "function",
#         "function": {
#             "name": "search_medical_services",
#             "description": (
#                 "Search clinic tests, consultations, or diagnostic services in the database "
#                 "by keyword/code and/or department to get price and turnaround hours."
#             ),
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "search": {
#                         "type": "string",
#                         "description": "Optional search keyword such as CBC, HbA1c, X-Ray, or consultation.",
#                     },
#                     "department": {
#                         "type": "string",
#                         "description": "Optional department name such as Pathology, Biochemistry, Radiology, or Outpatient.",
#                     },
#                 },
#                 "required": [],
#             },
#         },
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "lookup_appointments",
#             "description": (
#                 "Look up scheduled, completed, or cancelled patient appointments in the database "
#                 "by patient name or status."
#             ),
#             "parameters": {
#                 "type": "object",
#                 "properties": {
#                     "patient_name": {
#                         "type": "string",
#                         "description": "Optional partial or full patient name.",
#                     },
#                     "status": {
#                         "type": "string",
#                         "description": "Optional appointment status: scheduled, completed, or cancelled.",
#                     },
#                 },
#                 "required": [],
#             },
#         },
#     },
# ]


# class AgentToolExecutor:
#     def __init__(
#         self,
#         service_repo: ServiceRepository,
#         appointment_repo: AppointmentRepository,
#     ) -> None:
#         self.service_repo = service_repo
#         self.appointment_repo = appointment_repo

#     async def execute_tool(self, name: str, raw_args: str | dict[str, Any]) -> tuple[str, str]:
#         if isinstance(raw_args, str):
#             args = json.loads(raw_args) if raw_args.strip() else {}
#         else:
#             args = raw_args or {}

#         if name == "search_medical_services":
#             rows = await self.service_repo.list_services(
#                 search=args.get("search"),
#                 department=args.get("department"),
#             )
#             items = [
#                 {
#                     "id": r.id,
#                     "code": r.code,
#                     "name": r.name,
#                     "department": r.department,
#                     "price": r.price,
#                     "turnaround_hours": r.turnaround_hours,
#                 }
#                 for r in rows
#             ]
#             payload = json.dumps({"count": len(items), "services": items})
#             summary = f"Found {len(items)} service(s)"
#             return payload, summary

#         if name == "lookup_appointments":
#             rows = await self.appointment_repo.list_appointments(
#                 patient_name=args.get("patient_name"),
#                 status=args.get("status"),
#             )
#             items = [
#                 {
#                     "id": r.id,
#                     "patient_name": r.patient_name,
#                     "phone": r.phone,
#                     "service_id": r.service_id,
#                     "scheduled_for": r.scheduled_for.isoformat(),
#                     "status": r.status,
#                     "notes": r.notes,
#                 }
#                 for r in rows
#             ]
#             payload = json.dumps({"count": len(items), "appointments": items})
#             summary = f"Found {len(items)} appointment(s)"
#             return payload, summary

#         error_payload = json.dumps({"error": f"Unknown tool '{name}'."})
#         return error_payload, f"Unknown tool '{name}'"