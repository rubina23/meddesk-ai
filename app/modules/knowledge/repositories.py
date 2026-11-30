from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.knowledge.models import SopChunk


class KnowledgeRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def add_chunks(
        self,
        document_title: str,
        chunks: list[tuple[int, str, list[float]]],
    ) -> int:
        for chunk_index, content, embedding in chunks:
            self.db.add(
                SopChunk(
                    document_title=document_title,
                    chunk_index=chunk_index,
                    content=content,
                    embedding=embedding,
                )
            )
        await self.db.commit()
        return len(chunks)

    async def search_similar_chunks(
        self,
        query_embedding: list[float],
        limit: int = 3,
    ) -> list[tuple[SopChunk, float]]:
        distance_expr = SopChunk.embedding.cosine_distance(query_embedding)
        stmt = (
            select(SopChunk, distance_expr.label("distance"))
            .order_by(distance_expr.asc())
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return [(row[0], float(row[1])) for row in result.all()]

    async def delete_chunk(self, chunk_id: int) -> bool:
        stmt = delete(SopChunk).where(SopChunk.id == chunk_id)
        result = await self.db.execute(stmt)
        await self.db.commit()
        return (result.rowcount or 0) > 0




# from sqlalchemy import select
# from sqlalchemy.ext.asyncio import AsyncSession

# from app.modules.knowledge.models import SopChunk


# class KnowledgeRepository:
#     def __init__(self, db: AsyncSession) -> None:
#         self.db = db

#     async def add_chunks(
#         self,
#         document_title: str,
#         chunks: list[tuple[int, str, list[float]]],
#     ) -> int:
#         for chunk_index, content, embedding in chunks:
#             self.db.add(
#                 SopChunk(
#                     document_title=document_title,
#                     chunk_index=chunk_index,
#                     content=content,
#                     embedding=embedding,
#                 )
#             )
#         await self.db.commit()
#         return len(chunks)

#     async def search_similar_chunks(
#         self,
#         query_embedding: list[float],
#         limit: int = 3,
#     ) -> list[tuple[SopChunk, float]]:
#         distance_expr = SopChunk.embedding.cosine_distance(query_embedding)
#         stmt = (
#             select(SopChunk, distance_expr.label("distance"))
#             .order_by(distance_expr.asc())
#             .limit(limit)
#         )
#         result = await self.db.execute(stmt)
#         return [(row[0], float(row[1])) for row in result.all()]