"""OpenAI-compatible LLM client (Groq by default) via HTTP."""

from __future__ import annotations

from typing import Any

import requests
from fastapi import HTTPException

from app.core.config import settings

ALLOWED_PROVIDERS = {"groq"}


def _resolve_credentials(
    *,
    provider: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
) -> tuple[str, str, str]:
    resolved_provider = (provider or settings.DEFAULT_LLM_PROVIDER).strip().lower()
    if resolved_provider not in ALLOWED_PROVIDERS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported LLM provider: {resolved_provider}",
        )

    key = (api_key or "").strip()
    if not key:
        raise HTTPException(
            status_code=500,
            detail="GROQ_API_KEY is not configured on the server",
        )

    url = (base_url or settings.GROQ_BASE_URL).rstrip("/")
    return resolved_provider, key, url


def get_openai_compatible_client(
    *,
    provider: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
) -> dict[str, str]:
    """
    Resolve Groq credentials for OpenAI-compatible chat completions.

    Mirrors:
        OpenAI(api_key=..., base_url="https://api.groq.com/openai/v1")
    """
    resolved_provider, key, url = _resolve_credentials(
        provider=provider,
        api_key=api_key,
        base_url=base_url,
    )
    return {
        "provider": resolved_provider,
        "api_key": key,
        "base_url": url,
    }


def chat_completion(
    *,
    messages: list[dict[str, str]],
    model: str | None = None,
    temperature: float = 0.7,
    provider: str | None = None,
    base_url: str | None = None,
    api_key: str | None = None,
) -> dict[str, Any]:
    """
    POST /chat/completions on the Groq OpenAI-compatible API.

    Equivalent to:
        client.chat.completions.create(model=..., messages=..., temperature=...)
    """
    creds = get_openai_compatible_client(
        provider=provider,
        api_key=api_key,
        base_url=base_url,
    )
    resolved_model = (model or settings.DEFAULT_LLM_MODEL).strip()
    if not resolved_model:
        raise HTTPException(status_code=400, detail="LLM model is required")

    endpoint = f"{creds['base_url']}/chat/completions"
    try:
        response = requests.post(
            endpoint,
            headers={
                "Authorization": f"Bearer {creds['api_key']}",
                "Content-Type": "application/json",
            },
            json={
                "model": resolved_model,
                "messages": messages,
                "temperature": temperature,
            },
            timeout=60,
        )
    except requests.RequestException as exc:
        raise HTTPException(
            status_code=502,
            detail=f"LLM request failed: {exc}",
        ) from exc

    if response.status_code >= 400:
        detail = response.text
        try:
            detail = response.json()
        except ValueError:
            pass
        raise HTTPException(
            status_code=502,
            detail=f"LLM request failed ({response.status_code}): {detail}",
        )

    payload = response.json()
    choices = payload.get("choices") or []
    message = (choices[0] or {}).get("message") if choices else {}
    content = (message or {}).get("content") or ""

    return {
        "provider": creds["provider"],
        "model": resolved_model,
        "content": content,
        "raw_id": payload.get("id"),
    }
