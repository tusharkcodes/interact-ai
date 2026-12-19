import re
from openai import OpenAI, AsyncOpenAI


async def generate_response(
    llm_config: dict,
    messages: list[dict],
    tools: list[dict],
):
    client = AsyncOpenAI(
        api_key=llm_config["api_key"],
        base_url=llm_config.get("base_url"),
    )

    # response = await client.chat.completions.create(
    #     model=llm_config["model"],
    #     temperature=llm_config.get("temperature", 0.3),
    #     max_tokens=llm_config.get("max_tokens", 400),
    #     messages=messages,
    #     tools=tools if tools else "none",
    #     tool_choice="auto" if tools else "none",
    # )

    response = await client.chat.completions.create(
    model=llm_config["model"],
    temperature=llm_config.get("temperature", 0.3),
    max_tokens=llm_config.get("max_tokens", 400),
    messages=messages,
    **(
        {"tools": tools, "tool_choice": "auto"}
        if tools
        else {"tool_choice": "none"}
    ),
)

    return response.choices[0].message