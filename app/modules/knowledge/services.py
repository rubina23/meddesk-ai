from app.integrations.embeddings.client import EmbeddingClient
from app.modules.knowledge.models import SopChunk
from app.modules.knowledge.repositories import KnowledgeRepository


def chunk_text(text: str, chunk_size: int = 350, overlap: int = 50) -> list[str]:
    cleaned = " ".join(text.split())
    if not cleaned:
        return []

    chunks: list[str] = []
    start = 0
    step = max(1, chunk_size - overlap)
    while start < len(cleaned):
        part = cleaned[start : start + chunk_size].strip()
        if part:
            chunks.append(part)
        start += step
    return chunks


class KnowledgeService:
    def __init__(
        self,
        repository: KnowledgeRepository,
        embedding_client: EmbeddingClient,
    ) -> None:
        self.repository = repository
        self.embedding_client = embedding_client

    async def ingest_document(self, document_title: str, raw_text: str) -> int:
        pieces = chunk_text(raw_text)
        if not pieces:
            return 0
        vectors = await self.embedding_client.embed_texts(pieces)
        indexed_chunks = [
            (idx, piece, vec)
            for idx, (piece, vec) in enumerate(zip(pieces, vectors, strict=True))
        ]
        return await self.repository.add_chunks(
            document_title=document_title.strip(),
            chunks=indexed_chunks,
        )

    async def retrieve_relevant_chunks(
        self,
        query: str,
        limit: int = 3,
        max_distance: float = 0.65,
    ) -> list[SopChunk]:
        query_vec = await self.embedding_client.embed_query(query)
        scored = await self.repository.search_similar_chunks(query_embedding=query_vec, limit=limit)
        return [chunk for chunk, distance in scored if distance <= max_distance]

    async def delete_chunk(self, chunk_id: int) -> bool:
        return await self.repository.delete_chunk(chunk_id)




# from app.integrations.embeddings.client import EmbeddingClient
# from app.modules.knowledge.models import SopChunk
# from app.modules.knowledge.repositories import KnowledgeRepository


# def chunk_text(text: str, chunk_size: int = 350, overlap: int = 50) -> list[str]:
#     cleaned = " ".join(text.split())
#     if not cleaned:
#         return []

#     chunks: list[str] = []
#     start = 0
#     step = max(1, chunk_size - overlap)
#     while start < len(cleaned):
#         part = cleaned[start : start + chunk_size].strip()
#         if part:
#             chunks.append(part)
#         start += step
#     return chunks


# class KnowledgeService:
#     def __init__(
#         self,
#         repository: KnowledgeRepository,
#         embedding_client: EmbeddingClient,
#     ) -> None:
#         self.repository = repository
#         self.embedding_client = embedding_client

#     async def ingest_document(self, document_title: str, raw_text: str) -> int:
#         pieces = chunk_text(raw_text)
#         if not pieces:
#             return 0
#         vectors = await self.embedding_client.embed_texts(pieces)
#         indexed_chunks = [
#             (idx, piece, vec)
#             for idx, (piece, vec) in enumerate(zip(pieces, vectors, strict=True))
#         ]
#         return await self.repository.add_chunks(
#             document_title=document_title.strip(),
#             chunks=indexed_chunks,
#         )

#     async def retrieve_relevant_chunks(
#         self,
#         query: str,
#         limit: int = 3,
#         max_distance: float = 0.65,
#     ) -> list[SopChunk]:
#         query_vec = await self.embedding_client.embed_query(query)
#         scored = await self.repository.search_similar_chunks(query_embedding=query_vec, limit=limit)
#         return [chunk for chunk, distance in scored if distance <= max_distance]