def build_prompt(
    system_prompt: str,
    user_message: str,
    retrieved_chunks: list[dict],
) -> str:

    context = "\n\n".join(
        chunk["content"]
        for chunk in retrieved_chunks
    )

    if not context:
        context = "No relevant knowledge base information was found."

    return f"""
{system_prompt}

Use the following knowledge base context to answer the user.
If the answer is not available in the context, do not invent information.

KNOWLEDGE BASE CONTEXT:
{context}

USER QUESTION:
{user_message}
"""