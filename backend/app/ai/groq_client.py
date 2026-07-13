import asyncio
import json
from functools import lru_cache
from typing import TypeVar

from groq import (
    APIConnectionError,
    APITimeoutError,
    AsyncGroq,
    InternalServerError,
    RateLimitError,
)
from pydantic import BaseModel, ValidationError

from app.core.config import get_settings
from app.core.logging_config import get_logger

settings = get_settings()
logger = get_logger("app.ai.groq_client")

ModelT = TypeVar("ModelT", bound=BaseModel)

# Transient errors worth retrying (rate limit, timeout, connection drop,
# Groq-side 5xx). Anything else (bad request, auth failure, schema/parse
# error) is not retried here — retrying a malformed request just wastes time.
TRANSIENT_ERRORS = (RateLimitError, APITimeoutError, APIConnectionError, InternalServerError)
MAX_RETRIES = 2
BASE_BACKOFF_SECONDS = 1.5


class GroqNotConfiguredError(Exception):
    """Raised when an agent tries to call Groq but no API key is set."""


@lru_cache
def get_groq_client() -> AsyncGroq:
    """
    The one shared Groq client instance every agent uses (per the Milestone 3
    requirement of a single shared client rather than one-per-agent). Cached
    so the underlying httpx connection pool is reused across all 7 agents in
    a simulation run. Async client, matching the rest of the app's async
    SQLAlchemy/FastAPI stack.
    """
    return AsyncGroq(api_key=settings.groq_api_key or None)


async def _create_completion_with_retry(client: AsyncGroq, **kwargs):
    """Retries transient Groq/network errors with exponential backoff.
    Non-transient errors (bad request, auth, etc.) propagate immediately."""
    last_exc: Exception | None = None
    for attempt in range(MAX_RETRIES + 1):
        try:
            return await client.chat.completions.create(**kwargs)
        except TRANSIENT_ERRORS as exc:
            last_exc = exc
            if attempt < MAX_RETRIES:
                backoff = BASE_BACKOFF_SECONDS * (2**attempt)
                logger.warning(
                    "groq_transient_error_retrying",
                    extra={
                        "context": {
                            "attempt": attempt + 1,
                            "max_retries": MAX_RETRIES,
                            "backoff_seconds": backoff,
                            "error": str(exc),
                        }
                    },
                )
                await asyncio.sleep(backoff)
    raise last_exc


async def call_structured(
    *,
    system_prompt: str,
    user_prompt: str,
    output_model: type[ModelT],
    temperature: float = 0.2,
    max_tokens: int = 2000,
) -> ModelT:
    """
    Calls the shared Groq client and returns a validated instance of
    `output_model`. Tries strict JSON-schema mode first (true structured
    output); if the model/account doesn't support that, falls back to
    JSON-object mode with the schema embedded in the prompt. Each attempt
    retries transient errors (rate limits, timeouts, 5xx) with backoff before
    falling through. Raises on total failure so the caller (an agent node)
    can mark its AgentRun 'failed' with a clear reason instead of silently
    returning garbage.
    """
    if not settings.groq_api_key:
        raise GroqNotConfiguredError(
            "GROQ_API_KEY is not set. Add it to backend/.env to run the agent pipeline."
        )

    client = get_groq_client()
    schema = output_model.model_json_schema()

    # --- Attempt 1: strict JSON-schema structured output ---
    try:
        response = await _create_completion_with_retry(
            client,
            model=settings.groq_model,
            temperature=temperature,
            max_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": output_model.__name__,
                    "schema": schema,
                    "strict": True,
                },
            },
        )
        raw = response.choices[0].message.content
        return output_model.model_validate_json(raw)
    except Exception as exc:  # noqa: BLE001 - deliberately broad, see fallback below
        logger.warning(
            "groq_json_schema_mode_failed",
            extra={"context": {"model": output_model.__name__, "error": str(exc)}},
        )

    # --- Attempt 2: JSON-object mode with the schema embedded in the prompt ---
    try:
        response = await _create_completion_with_retry(
            client,
            model=settings.groq_model,
            temperature=temperature,
            max_tokens=max_tokens,
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"{system_prompt}\n\nRespond with ONLY a single JSON object matching "
                        f"this JSON Schema, no prose, no markdown fences:\n{json.dumps(schema)}"
                    ),
                },
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
        )
        raw = response.choices[0].message.content
        return output_model.model_validate_json(raw)
    except (ValidationError, Exception) as exc:  # noqa: BLE001
        logger.error(
            "groq_structured_call_failed",
            extra={"context": {"model": output_model.__name__, "error": str(exc)}},
        )
        raise
