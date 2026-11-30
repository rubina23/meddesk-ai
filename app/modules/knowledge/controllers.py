from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from app.modules.auth.dependencies import get_current_user, require_admin
from app.modules.knowledge.dependencies import get_knowledge_service
from app.modules.knowledge.services import KnowledgeService

router = APIRouter(prefix="/knowledge", tags=["SOP Knowledge (RAG)"])


class SopIngestRequest(BaseModel):
    document_title: str = Field(..., min_length=2, max_length=180)
    content: str = Field(..., min_length=10)


class SopChunkMatch(BaseModel):
    id: int
    document_title: str
    chunk_index: int
    content: str


@router.post(
    "/ingest",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
async def ingest_sop_document(
    payload: SopIngestRequest,
    service: KnowledgeService = Depends(get_knowledge_service),
):
    inserted = await service.ingest_document(
        document_title=payload.document_title,
        raw_text=payload.content,
    )
    return {
        "document_title": payload.document_title,
        "chunks_stored": inserted,
    }


@router.get(
    "/search",
    response_model=list[SopChunkMatch],
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(get_current_user)],
)
async def search_sop_chunks(
    q: str = Query(..., min_length=2),
    service: KnowledgeService = Depends(get_knowledge_service),
):
    return await service.retrieve_relevant_chunks(query=q)


@router.delete(
    "/chunks/{chunk_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
async def delete_sop_chunk(
    chunk_id: int,
    service: KnowledgeService = Depends(get_knowledge_service),
):
    deleted = await service.delete_chunk(chunk_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"SOP chunk #{chunk_id} not found.",
        )



# from fastapi import APIRouter, Depends, Query, status
# from pydantic import BaseModel, Field

# from app.modules.auth.dependencies import get_current_user, require_admin
# from app.modules.knowledge.dependencies import get_knowledge_service
# from app.modules.knowledge.services import KnowledgeService

# router = APIRouter(prefix="/knowledge", tags=["SOP Knowledge (RAG)"])


# class SopIngestRequest(BaseModel):
#     document_title: str = Field(..., min_length=2, max_length=180)
#     content: str = Field(..., min_length=10)


# class SopChunkMatch(BaseModel):
#     id: int
#     document_title: str
#     chunk_index: int
#     content: str


# @router.post(
#     "/ingest",
#     status_code=status.HTTP_201_CREATED,
#     dependencies=[Depends(require_admin)],
# )
# async def ingest_sop_document(
#     payload: SopIngestRequest,
#     service: KnowledgeService = Depends(get_knowledge_service),
# ):
#     inserted = await service.ingest_document(
#         document_title=payload.document_title,
#         raw_text=payload.content,
#     )
#     return {
#         "document_title": payload.document_title,
#         "chunks_stored": inserted,
#     }


# @router.get(
#     "/search",
#     response_model=list[SopChunkMatch],
#     status_code=status.HTTP_200_OK,
#     dependencies=[Depends(get_current_user)],
# )
# async def search_sop_chunks(
#     q: str = Query(..., min_length=2),
#     service: KnowledgeService = Depends(get_knowledge_service),
# ):
#     return await service.retrieve_relevant_chunks(query=q)