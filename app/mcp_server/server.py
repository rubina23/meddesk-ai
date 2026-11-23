from mcp.server.fastmcp import FastMCP

from app.database import SessionLocal
from app.modules.appointments.repositories import AppointmentRepository
from app.modules.appointments.services import AppointmentService
from app.modules.knowledge.repositories import KnowledgeRepository
from app.modules.services_catalog.repositories import ServiceRepository
from app.modules.services_catalog.services import ServiceCatalogService

mcp = FastMCP("MedDesk AI MCP Server")


@mcp.tool()
async def list_services_tool(
    search: str | None = None,
    department: str | None = None,
) -> list[dict]:
    """Search medical services/tests from the database by keyword or department."""
    async with SessionLocal() as db:
        service = ServiceCatalogService(ServiceRepository(db))
        rows = await service.list_services(search=search, department=department)
        return [
            {
                "id": r.id,
                "code": r.code,
                "name": r.name,
                "department": r.department,
                "price": r.price,
                "turnaround_hours": r.turnaround_hours,
            }
            for r in rows
        ]


@mcp.tool()
async def get_appointments_tool(
    patient_name: str | None = None,
    status: str | None = None,
) -> list[dict]:
    """Query patient appointments from the database by patient name or status."""
    async with SessionLocal() as db:
        service = AppointmentService(
            AppointmentRepository(db),
            ServiceRepository(db),
        )
        rows = await service.list_appointments(patient_name=patient_name, status=status)
        return [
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


@mcp.resource("meddesk://sop/overview")
async def sop_overview_resource() -> str:
    """Return a summary of available SOP documents and stored chunks in PostgreSQL."""
    async with SessionLocal() as db:
        repo = KnowledgeRepository(db)
        recent_chunks = await repo.search_similar_chunks(
            query_embedding=[0.0] * 384,
            limit=5,
        )
        if not recent_chunks:
            return "No SOP documents ingested yet."

        lines = ["MedDesk AI SOP Knowledge Overview:"]
        for chunk, _ in recent_chunks:
            lines.append(f"- {chunk.document_title} (chunk {chunk.chunk_index}): {chunk.content[:140]}...")
        return "\n".join(lines)


@mcp.prompt()
def clinic_triage_prompt(patient_complaint: str, department: str = "Outpatient") -> str:
    """Generate a structured front-desk & triage checklist prompt for a clinic staff member."""
    return (
        f"You are assisting a clinic staff member in the {department} department.\n"
        f"Patient complaint / request: {patient_complaint}\n"
        "1. Check if urgent triage red flags apply.\n"
        "2. Verify relevant service pricing/turnaround or appointment status from the database.\n"
        "3. Provide clear, polite next steps grounded strictly in clinic SOPs."
    )