import asyncio

from app.database import SessionLocal
from app.integrations.embeddings.client import EmbeddingClient
from app.modules.knowledge.repositories import KnowledgeRepository
from app.modules.knowledge.services import KnowledgeService

SAMPLE_SOPS = [
    (
        "Sample Collection & Fasting SOP v1.2",
        """
        Fasting Blood Glucose and Lipid Profile patients must fast for 8 to 12 hours prior to sample collection.
        Plain water is permitted during fasting, while tea, coffee, juice, and snacks are strictly prohibited.
        For HbA1c testing, no fasting is required and blood samples can be collected at any time of day.
        Label every specimen tube with patient full name, collection timestamp, and test code before dispatch to laboratory.
        """,
    ),
    (
        "Emergency Triage & Infection Control Protocol",
        """
        Patients arriving with chest pain, severe shortness of breath, or active bleeding must be triaged immediately to the emergency bay.
        Hand hygiene with alcohol-based rub or soap and water is mandatory before and after every patient contact.
        Biohazard sharps must be disposed of immediately into puncture-resistant yellow containers without recapping needles.
        """,
    ),
]


async def run_ingest() -> None:
    async with SessionLocal() as db:
        repo = KnowledgeRepository(db)
        service = KnowledgeService(repository=repo, embedding_client=EmbeddingClient())
        total = 0
        for title, doc_text in SAMPLE_SOPS:
            count = await service.ingest_document(document_title=title, raw_text=doc_text)
            total += count
            print(f"Ingested '{title}': {count} chunks")
        print(f"Total chunks stored: {total}")


if __name__ == "__main__":
    asyncio.run(run_ingest())
    