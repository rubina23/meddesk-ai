import json
from typing import Any

from app.integrations.llm.client import LLMClient
from app.integrations.llm.prompts import MEDDESK_SYSTEM_PROMPT
from app.modules.agent.schemas import ChatRequest, ChatResponse, ToolCallTrace
from app.modules.agent.tools import AGENT_TOOLS_SCHEMA, AgentToolExecutor
from app.modules.knowledge.services import KnowledgeService


class AgentChatService:
    def __init__(
        self,
        llm_client: LLMClient,
        tool_executor: AgentToolExecutor,
        knowledge_service: KnowledgeService,
    ) -> None:
        self.llm_client = llm_client
        self.tool_executor = tool_executor
        self.knowledge_service = knowledge_service

    async def handle_chat(self, payload: ChatRequest) -> ChatResponse:
        sop_chunks = await self.knowledge_service.retrieve_relevant_chunks(payload.message)
        rag_used = len(sop_chunks) > 0

        if rag_used:
            context_blocks = "\n\n".join(
                f"[{c.document_title} | chunk {c.chunk_index}]: {c.content}"
                for c in sop_chunks
            )
            system_content = (
                f"{MEDDESK_SYSTEM_PROMPT}\n\n"
                "Relevant SOP Context retrieved from database:\n"
                f"{context_blocks}\n\n"
                "Answer using the SOP context above when applicable."
            )
        else:
            system_content = (
                f"{MEDDESK_SYSTEM_PROMPT}\n\n"
                "SOP Context Status: No relevant SOP chunks were found in the knowledge base for this query. "
                "If the user is asking about an SOP, protocol, or policy not found in the knowledge base, "
                "explicitly state that no relevant information was found in the SOP documents."
            )

        messages: list[dict[str, Any]] = [{"role": "system", "content": system_content}]

        for item in payload.history:
            messages.append({"role": item.role, "content": item.content})

        messages.append({"role": "user", "content": payload.message})

        tools_used: list[ToolCallTrace] = []
        max_steps = 4

        for _ in range(max_steps):
            assistant_msg = await self.llm_client.chat_completion(
                messages=messages,
                tools=AGENT_TOOLS_SCHEMA,
            )
            tool_calls = assistant_msg.get("tool_calls") or []

            if not tool_calls:
                reply_text = (assistant_msg.get("content") or "").strip()
                return ChatResponse(
                    reply=reply_text or "I could not generate a response.",
                    tools_used=tools_used,
                    rag_used=rag_used,
                )

            messages.append(assistant_msg)

            for call in tool_calls:
                call_id = call["id"]
                fn_info = call.get("function") or {}
                fn_name = fn_info.get("name", "")
                raw_args = fn_info.get("arguments", "{}")

                parsed_args = (
                    json.loads(raw_args)
                    if isinstance(raw_args, str) and raw_args.strip()
                    else {}
                )
                tool_result_json, summary = await self.tool_executor.execute_tool(
                    fn_name, parsed_args
                )

                tools_used.append(
                    ToolCallTrace(
                        tool_name=fn_name,
                        arguments=parsed_args if isinstance(parsed_args, dict) else {},
                        result_summary=summary,
                    )
                )

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call_id,
                        "content": tool_result_json,
                    }
                )

        final_msg = await self.llm_client.chat_completion(messages=messages, tools=None)
        return ChatResponse(
            reply=(final_msg.get("content") or "Done.").strip(),
            tools_used=tools_used,
            rag_used=rag_used,
        )








# import json
# from typing import Any

# from app.integrations.llm.client import LLMClient
# from app.integrations.llm.prompts import MEDDESK_SYSTEM_PROMPT
# from app.modules.agent.schemas import ChatRequest, ChatResponse, ToolCallTrace
# from app.modules.agent.tools import AGENT_TOOLS_SCHEMA, AgentToolExecutor


# class AgentChatService:
#     def __init__(
#         self,
#         llm_client: LLMClient,
#         tool_executor: AgentToolExecutor,
#     ) -> None:
#         self.llm_client = llm_client
#         self.tool_executor = tool_executor

#     async def handle_chat(self, payload: ChatRequest) -> ChatResponse:
#         messages: list[dict[str, Any]] = [{"role": "system", "content": MEDDESK_SYSTEM_PROMPT}]

#         for item in payload.history:
#             messages.append({"role": item.role, "content": item.content})

#         messages.append({"role": "user", "content": payload.message})

#         tools_used: list[ToolCallTrace] = []
#         max_steps = 4

#         for _ in range(max_steps):
#             assistant_msg = await self.llm_client.chat_completion(
#                 messages=messages,
#                 tools=AGENT_TOOLS_SCHEMA,
#             )
#             tool_calls = assistant_msg.get("tool_calls") or []

#             if not tool_calls:
#                 reply_text = (assistant_msg.get("content") or "").strip()
#                 return ChatResponse(
#                     reply=reply_text or "I could not generate a response.",
#                     tools_used=tools_used,
#                     rag_used=False,
#                 )

#             messages.append(assistant_msg)

#             for call in tool_calls:
#                 call_id = call["id"]
#                 fn_info = call.get("function") or {}
#                 fn_name = fn_info.get("name", "")
#                 raw_args = fn_info.get("arguments", "{}")

#                 parsed_args = json.loads(raw_args) if isinstance(raw_args, str) and raw_args.strip() else {}
#                 tool_result_json, summary = await self.tool_executor.execute_tool(fn_name, parsed_args)

#                 tools_used.append(
#                     ToolCallTrace(
#                         tool_name=fn_name,
#                         arguments=parsed_args if isinstance(parsed_args, dict) else {},
#                         result_summary=summary,
#                     )
#                 )

#                 messages.append(
#                     {
#                         "role": "tool",
#                         "tool_call_id": call_id,
#                         "content": tool_result_json,
#                     }
#                 )

#         final_msg = await self.llm_client.chat_completion(messages=messages, tools=None)
#         return ChatResponse(
#             reply=(final_msg.get("content") or "Done.").strip(),
#             tools_used=tools_used,
#             rag_used=False,
#         )