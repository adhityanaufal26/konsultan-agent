"""Thin async wrapper around Anthropic's messages API.

Responsibilities:
- retry on transient errors
- compute cost + log usage
- support structured JSON output via Pydantic
- support tool use loop
"""

from __future__ import annotations

import json
from typing import Any, TypeVar

from anthropic import AsyncAnthropic
from anthropic.types import Message as AnthropicMessage
from pydantic import BaseModel, ValidationError
from tenacity import (
    AsyncRetrying,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.agents._model_router import AgentRole, compute_cost_usd, select_model
from app.config import get_settings
from app.logging_setup import get_logger
from app.schemas.state import CostLedger

log = get_logger(__name__)

T = TypeVar("T", bound=BaseModel)


class LLMError(RuntimeError):
    """Raised when the LLM fails after retries or returns an invalid response."""


def _client() -> AsyncAnthropic:
    settings = get_settings()
    return AsyncAnthropic(api_key=settings.anthropic_api_key)


async def _call_with_retry(**kwargs: Any) -> AnthropicMessage:
    """Wrap the anthropic call with exponential backoff."""
    from anthropic import APIError, APIStatusError, RateLimitError

    client = _client()

    async for attempt in AsyncRetrying(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1.5, min=2, max=20),
        retry=retry_if_exception_type((RateLimitError, APIStatusError, APIError)),
        reraise=True,
    ):
        with attempt:
            return await client.messages.create(**kwargs)

    raise LLMError("Exhausted LLM retries without response.")  # pragma: no cover


async def chat(
    *,
    role: AgentRole,
    system: str,
    user: str,
    tools: list[dict[str, Any]] | None = None,
    max_tokens: int = 2048,
    temperature: float = 0.4,
    ledger: CostLedger | None = None,
) -> AnthropicMessage:
    """Plain chat call. Returns the raw Anthropic Message."""
    model = select_model(role)
    log.debug("llm.call", model=model, role=role, max_tokens=max_tokens)

    params: dict[str, Any] = {
        "model": model,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "system": system,
        "messages": [{"role": "user", "content": user}],
    }
    if tools:
        params["tools"] = tools

    resp = await _call_with_retry(**params)

    if ledger is not None and resp.usage is not None:
        cost = compute_cost_usd(model, resp.usage.input_tokens, resp.usage.output_tokens)
        ledger.add(model, resp.usage.input_tokens, resp.usage.output_tokens, cost)
        log.info(
            "llm.usage",
            model=model,
            input_tokens=resp.usage.input_tokens,
            output_tokens=resp.usage.output_tokens,
            cost_usd=round(cost, 4),
        )
    return resp


def _extract_text(resp: AnthropicMessage) -> str:
    """Concatenate text blocks from a response."""
    parts: list[str] = []
    for block in resp.content:
        if getattr(block, "type", None) == "text":
            parts.append(block.text)  # type: ignore[attr-defined]
    return "\n".join(parts).strip()


async def chat_text(
    *,
    role: AgentRole,
    system: str,
    user: str,
    max_tokens: int = 2048,
    temperature: float = 0.4,
    ledger: CostLedger | None = None,
) -> str:
    resp = await chat(
        role=role,
        system=system,
        user=user,
        max_tokens=max_tokens,
        temperature=temperature,
        ledger=ledger,
    )
    return _extract_text(resp)


def _strip_json_fence(text: str) -> str:
    """Remove ```json ... ``` fences the model often wraps output with."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        lines = lines[1:]  # drop opening fence
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text


async def chat_structured(
    *,
    role: AgentRole,
    system: str,
    user: str,
    schema: type[T],
    max_tokens: int = 4096,
    temperature: float = 0.2,
    ledger: CostLedger | None = None,
) -> T:
    """Call the model asking for JSON matching a Pydantic schema.

    We instruct the model (via system prompt suffix) to output ONLY JSON.
    One automatic retry is attempted if parsing fails.
    """
    schema_desc = json.dumps(schema.model_json_schema(), indent=2, ensure_ascii=False)
    hardened_system = (
        f"{system}\n\n"
        "OUTPUT FORMAT:\n"
        "Balas HANYA dengan JSON valid yang cocok dengan schema di bawah. "
        "Tanpa markdown code fence, tanpa komentar, tanpa teks lain.\n\n"
        f"Schema:\n{schema_desc}"
    )

    last_error: Exception | None = None
    for attempt_idx in range(2):
        resp_text = await chat_text(
            role=role,
            system=hardened_system,
            user=user,
            max_tokens=max_tokens,
            temperature=temperature if attempt_idx == 0 else 0.1,
            ledger=ledger,
        )
        cleaned = _strip_json_fence(resp_text)
        try:
            data = json.loads(cleaned)
            return schema.model_validate(data)
        except (json.JSONDecodeError, ValidationError) as exc:
            last_error = exc
            log.warning(
                "llm.structured.parse_failed",
                attempt=attempt_idx + 1,
                error=str(exc)[:300],
            )

    raise LLMError(f"Could not parse structured output after retries: {last_error!s}")
