from fastapi import APIRouter, Depends, status

from app.integrations.llm.client import LLMClient
from app.modules.agent.schemas import ChatRequest, ChatResponse
from app.modules.agent.services import AgentChatService
from app.modules.agent.tools import AgentToolExecutor
from app.modules.appointments.dependencies import get_appointment_repository
from app.modules.appointments.repositories import AppointmentRepository
from app.modules.auth.dependencies import get_current_user
from app.modules.knowledge.dependencies import get_knowledge_service
from app.modules.knowledge.services import KnowledgeService
from app.modules.services_catalog.dependencies import get_service_repository
from app.modules.services_catalog.repositories import ServiceRepository

router = APIRouter(prefix="/agent", tags=["AI Agent Chat"])


def get_agent_chat_service(
    service_repo: ServiceRepository = Depends(get_service_repository),
    appointment_repo: AppointmentRepository = Depends(get_appointment_repository),
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
) -> AgentChatService:
    llm_client = LLMClient()
    tool_executor = AgentToolExecutor(
        service_repo=service_repo,
        appointment_repo=appointment_repo,
    )
    return AgentChatService(
        llm_client=llm_client,
        tool_executor=tool_executor,
        knowledge_service=knowledge_service,
    )


@router.post(
    "/chat",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(get_current_user)],
)
async def chat_with_agent(
    payload: ChatRequest,
    service: AgentChatService = Depends(get_agent_chat_service),
):
    return await service.handle_chat(payload)









# from fastapi import APIRouter, Depends, status

# from app.integrations.llm.client import LLMClient
# from app.modules.agent.schemas import ChatRequest, ChatResponse
# from app.modules.agent.services import AgentChatService
# from app.modules.agent.tools import AgentToolExecutor
# from app.modules.appointments.dependencies import get_appointment_repository
# from app.modules.appointments.repositories import AppointmentRepository
# from app.modules.auth.dependencies import get_current_user
# from app.modules.services_catalog.dependencies import get_service_repository
# from app.modules.services_catalog.repositories import ServiceRepository

# router = APIRouter(prefix="/agent", tags=["AI Agent Chat"])


# def get_agent_chat_service(
#     service_repo: ServiceRepository = Depends(get_service_repository),
#     appointment_repo: AppointmentRepository = Depends(get_appointment_repository),
# ) -> AgentChatService:
#     llm_client = LLMClient()
#     tool_executor = AgentToolExecutor(
#         service_repo=service_repo,
#         appointment_repo=appointment_repo,
#     )
#     return AgentChatService(llm_client=llm_client, tool_executor=tool_executor)


# @router.post(
#     "/chat",
#     response_model=ChatResponse,
#     status_code=status.HTTP_200_OK,
#     dependencies=[Depends(get_current_user)],
# )
# async def chat_with_agent(
#     payload: ChatRequest,
#     service: AgentChatService = Depends(get_agent_chat_service),
# ):
#     return await service.handle_chat(payload)