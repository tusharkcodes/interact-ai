from app.rag.retrieval import retrieve_context
from app.rag.generation import generate_response


def playground_chat_service(
    message: str,
    shop_id: int,
    system_prompt: str,
    llm_config: dict,
    knowledge_base_ids: list[str],
    conversation_memory: str = "",
):

    # 1. Retrieve relevant chunks from Qdrant
    chunks = retrieve_context(
        query=message,
        # shop_id="tu-shark.myshopify.com",
        shop_id=shop_id,
        knowledge_base_ids=knowledge_base_ids,
        limit=5,
    )

    # 2. Prepare retrieved context
    context = "\n\n".join(
        chunk["content"]
        for chunk in chunks
    )
    # 3. Generate answer using configured LLM
    answer = generate_response(
        llm_config=llm_config,
        system_prompt=system_prompt,
        user_message=message,
        context=context,
        conversation_memory=conversation_memory,
    )

    return {
        "answer": answer,
        "retrieved_chunks": len(chunks),
    }
