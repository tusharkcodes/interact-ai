from app.rag.retrieval import retrieve_context
from app.rag.generation import generate_response
from typing import Any
from app.services.shopify_tools.executor import execute_tool
import re



# def playground_chat_service(
#     message: str,
#     shop_id: int,
#     system_prompt: str,
#     llm_config: dict,
#     knowledge_base_ids: list[str],
#     tool_configs: list[dict[str, Any]],
#     conversation_memory: str = "",
   
# ):

#     # 1. Retrieve relevant chunks from Qdrant
#     chunks = retrieve_context(
#         query=message,
#         shop_id="tu-shark.myshopify.com",
#         knowledge_base_ids=knowledge_base_ids,
#         limit=5,
#     )

#     # 2. Prepare retrieved context
#     context = "\n\n".join(
#         chunk["content"]
#         for chunk in chunks
#     )

#     # 3. Generate answer using configured LLM
#     answer = generate_response(
#         llm_config=llm_config,
#         system_prompt=system_prompt,
#         user_message=message,
#         context=context,
#         conversation_memory=conversation_memory,
#     )

#     return {
#         "answer": answer,
#         "retrieved_chunks": len(chunks),
#     }



import json
import logging
from typing import Any

logger = logging.getLogger(__name__)

_THINK_BLOCK_RE = re.compile(r"<think>.*?</think>", flags=re.DOTALL | re.IGNORECASE)


def _clean_answer(text: str) -> str:
    """Remove model reasoning tags and trim leftover blank lines."""
    cleaned = _THINK_BLOCK_RE.sub("", text or "")
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    return cleaned


async def playground_chat_service(
    message: str,
    shop_id: int,
    shop: str,
    access_token: str,
    system_prompt: str,
    llm_config: dict,
    knowledge_base_ids: list[str],
    tool_configs: list[[str, Any]],
    conversation_memory: str = "",
):


    # 1. Retrieve relevant chunks from Qdrant
    chunks = retrieve_context(
        query=message,
        shop_id=shop,
        knowledge_base_ids=knowledge_base_ids,
        limit=5,
    )

    # 2. Prepare retrieved context
    context = "\n\n".join(
        chunk["content"]
        for chunk in chunks
    )

    # 3. Prepare system prompt
    memory_block = ""

    if conversation_memory.strip():
        memory_block = f"""
CONVERSATION MEMORY:
{conversation_memory}
"""

    final_system_prompt = f"""
{system_prompt}

Use the knowledge-base context to answer questions
about store policies and general information.

Use available tools whenever live Shopify data
or external actions are required.

Never invent tool results.

KNOWLEDGE BASE CONTEXT:
{context}

{memory_block}
"""

    # 4. Prepare conversation messages
    messages = [
        {
            "role": "system",
            "content": final_system_prompt
        },
        {
            "role": "user",
            "content": message
        }
    ]

    # 5. Create an allowlist of tools assigned to this agent
    allowed_tools = {
        tool["function"]["name"]
        for tool in tool_configs
    }

    # 6. LLM and tool execution loop
    max_iterations = 5

    for _ in range(max_iterations):

        # Ask LLM to generate an answer or request a tool
        response = await generate_response(
            llm_config=llm_config,
            messages=messages,
            tools=tool_configs,
        )

        # 7. If no tool call, return final answer
        if not response.tool_calls:
            print(f"Response -----> INSIDE NO TOOL CALLS")
            answer = response.content or ""

            return {
                "answer": _clean_answer(answer),
                "retrieved_chunks": len(chunks),
            }

        # 8. Append assistant's tool-call message
        messages.append(
            response.model_dump(exclude_none=True)
        )

        # 9. Execute requested tools
        for tool_call in response.tool_calls:
 
            tool_name = tool_call.function.name

            print(f"Tool name ----->: {tool_name}")

            # Ensure the LLM only calls tools assigned to this agent
            if tool_name not in allowed_tools:
                tool_result = {
                    "success": False,
                    "error": "Tool is not enabled for this agent."
                }

            else:
                try:
                    tool_result = await execute_tool(
                        tool_name=tool_name,
                        arguments=tool_call.function.arguments,
                        shop=shop,
                        access_token=access_token,
                    )

                except Exception:
                    logger.exception(
                        "Tool execution failed: %s",
                        tool_name
                    )

                    tool_result = {
                        "success": False,
                        "error": "Tool execution failed."
                    }

            # 10. Send tool result back to LLM
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(
                    tool_result,
                    default=str
                )
            })

    return {
        "answer": "Unable to complete the request within the tool execution limit.",
        "retrieved_chunks": len(chunks),
    }
