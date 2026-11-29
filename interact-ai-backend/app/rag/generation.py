import re
from openai import OpenAI

_THINK_BLOCK_RE = re.compile(r"<think>.*?</think>", flags=re.DOTALL | re.IGNORECASE)


def _clean_answer(text: str) -> str:
    """Remove model reasoning tags and trim leftover blank lines."""
    cleaned = _THINK_BLOCK_RE.sub("", text or "")
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    return cleaned


def generate_response(
    llm_config: dict,
    system_prompt: str,
    user_message: str,
    context: str,
    conversation_memory: str = "",
) -> str:

    client = OpenAI(
        api_key=llm_config["api_key"],
        base_url=llm_config.get("base_url"),
    )

    memory_block = ""
    if conversation_memory and conversation_memory.strip():
        memory_block = f"""
CONVERSATION MEMORY:
{conversation_memory.strip()}
"""

    response = client.chat.completions.create(
        model=llm_config["model"],
        temperature=llm_config.get("temperature", 0.3),
        max_tokens=llm_config.get("max_tokens", 400),
        messages=[
            {
                "role": "system",
                "content": f"""
{system_prompt}

Use the knowledge-base context to answer the user's question.
Use conversation memory only for continuity (what was already discussed).
Do not invent facts that are missing from the knowledge-base context.

Response rules:
- Answer only the user's question; stay on that topic.
- Reply with 2–3 short bullet points (or 2–3 short sentences if bullets do not fit).
- Use only facts present in the context.
- Do not include <think> tags, chain-of-thought, reasoning steps, long headings, or extra sections.
- If the answer is not available in the context, say that you don't have enough information.
{memory_block}
KNOWLEDGE BASE CONTEXT:
{context}
""".strip(),
            },
            {
                "role": "user",
                "content": user_message,
            },
        ],
    )

    raw = response.choices[0].message.content or ""
    return _clean_answer(raw)
