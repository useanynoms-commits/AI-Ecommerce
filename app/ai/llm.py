"""Groq and Gemini clients used by chat, tools, and product copy generation."""
import json
import os
import logging
import uuid
import time
from typing import Iterable, Optional
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

import httpx
from dotenv import load_dotenv

from app.ai import provider_config

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "auto")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
GEMINI_DEFAULT_MODEL = "auto"
GEMINI_FALLBACK_MODELS = (
    "gemini-2.5-flash",
    "gemini-2.5-pro",
)
GEMINI_CHAT_URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
GEMINI_MODELS_URL = "https://generativelanguage.googleapis.com/v1beta/models"
AUTO_MODEL_PREFERENCE = (
    "gemini-2.5-flash",
    "gemini-2.5-pro",
)
_MODEL_CACHE = {}
logger = logging.getLogger(__name__)


def _gemini_chat(messages, *, api_key, model, temperature, max_tokens, tools=None):
    """Native Gemini generateContent adapter copied from the supplied Shopwave backend."""
    system = "\n".join(m.get("content", "") for m in messages if m.get("role") == "system")
    contents = []
    for message in messages:
        role = message.get("role")
        if role == "system":
            continue
        if role == "tool":
            try:
                result = json.loads(message.get("content", "{}"))
            except (TypeError, json.JSONDecodeError):
                result = {"result": message.get("content", "")}
            part = {"functionResponse": {"name": message.get("name", "tool"), "response": result}}
            if contents and contents[-1].get("_tool_response"):
                contents[-1]["parts"].append(part)
            else:
                contents.append({"role": "user", "parts": [part], "_tool_response": True})
        elif role in ("user", "assistant", "model"):
            parts = []
            if message.get("content"):
                parts.append({"text": message["content"]})
            for tool_call in message.get("tool_calls") or []:
                fn = tool_call.get("function", {})
                try:
                    args = json.loads(fn.get("arguments") or "{}")
                except json.JSONDecodeError:
                    args = {}
                if fn.get("name"):
                    part = {"functionCall": {"name": fn["name"], "args": args}}
                    if tool_call.get("thought_signature"):
                        part["thoughtSignature"] = tool_call["thought_signature"]
                    parts.append(part)
            contents.append({"role": "model" if role in ("assistant", "model") else "user", "parts": parts or [{"text": " "}]})

    for content in contents:
        content.pop("_tool_response", None)
    generation_config = {"temperature": temperature, "maxOutputTokens": max(max_tokens, 4096)}

    body = {"contents": contents, "generationConfig": generation_config}
    if system:
        body["systemInstruction"] = {"parts": [{"text": system}]}
    if tools:
        declarations = []
        for tool in tools:
            fn = tool.get("function", {})
            if fn.get("name"):
                declarations.append({"name": fn["name"], "description": fn.get("description", ""), "parameters": fn.get("parameters", {"type": "object", "properties": {}})})
        if declarations:
            body["tools"] = [{"functionDeclarations": declarations}]
            body["toolConfig"] = {"functionCallingConfig": {"mode": "AUTO"}}

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    request = Request(
        url,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    try:
        with urlopen(request, timeout=20) as response:
            payload = json.loads(response.read().decode())
    except HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:500]
        raise RuntimeError(f"Gemini request failed ({exc.code}): {detail}") from exc
    except (URLError, TimeoutError, OSError) as exc:
        reason = getattr(exc, "reason", exc)
        reason_text = str(reason).replace(api_key, "[redacted]")[:240]
        raise RuntimeError(f"Could not reach Gemini: {reason_text}") from exc

    candidates_out = payload.get("candidates") or []
    parts = ((candidates_out[0].get("content") or {}).get("parts") or []) if candidates_out else []
    text = "".join(part.get("text", "") for part in parts)
    calls = []
    for part in parts:
        call = part.get("functionCall")
        if call and call.get("name"):
            calls.append({"id": f"gemini_{uuid.uuid4().hex[:12]}", "type": "function", "thought_signature": part.get("thoughtSignature"), "function": {"name": call["name"], "arguments": json.dumps(call.get("args", {}))}})
    if not text and not calls:
        finish_reason = candidates_out[0].get("finishReason") if candidates_out else None
        block_reason = (payload.get("promptFeedback") or {}).get("blockReason")
        reason = block_reason or finish_reason or "no candidate text"
        raise RuntimeError(f"Gemini returned no text (reason: {reason}). Increase the response token limit or check model access.")
    return {"role": "assistant", "content": text, "tool_calls": calls, "model": model}


def list_models(db=None, *, api_key_override: Optional[str] = None) -> list[dict]:
    """Fetch models that advertise text generation using Google's Models API."""
    api_key = api_key_override or _settings(db).get("api_key", "")
    if not api_key:
        raise RuntimeError("Add a Gemini API key to load available models.")
    try:
        response = httpx.get(
            GEMINI_MODELS_URL,
            headers={"x-goog-api-key": api_key},
            params={"pageSize": 1000},
            timeout=5,
        )
        response.raise_for_status()
        payload = response.json()
    except (httpx.HTTPError, ValueError) as exc:
        status = getattr(getattr(exc, "response", None), "status_code", None)
        detail = f" (HTTP {status})" if status else ""
        raise RuntimeError(f"Gemini model listing failed{detail}: {type(exc).__name__}") from exc

    models = []
    for item in payload.get("models", []):
        name = str(item.get("name", ""))
        model_id = name.removeprefix("models/")
        methods = item.get("supportedGenerationMethods", [])
        if model_id.startswith("gemini-") and "generateContent" in methods:
            models.append({"id": model_id, "name": item.get("displayName") or model_id})
    return sorted(models, key=lambda item: item["id"])


def _auto_candidates(db=None, *, api_key_override: Optional[str] = None, configured: Optional[list[str]] = None) -> list[str]:
    now = time.monotonic()
    cached = _MODEL_CACHE.get(api_key_override)
    if cached and now - cached[0] < 300:
        available = cached[1]
    else:
        try:
            available = {item["id"] for item in list_models(db, api_key_override=api_key_override)}
            _MODEL_CACHE[api_key_override] = (now, available)
        except RuntimeError:
            _MODEL_CACHE[api_key_override] = (now, set())
            available = set()
    preferred = list(dict.fromkeys([*AUTO_MODEL_PREFERENCE, *(configured or [])]))
    if available:
        preferred = [model for model in preferred if model in available]
        preferred.extend(sorted(model for model in available if model.startswith("gemini-")
                                and ("flash" in model or "pro" in model)
                                and not any(word in model for word in ("lite", "image", "audio", "tts", "live", "embedding"))
                                and model not in preferred))
    return preferred[:3] or list(GEMINI_FALLBACK_MODELS)


def _retryable_model_error(exc: Exception) -> bool:
    status = getattr(getattr(exc, "response", None), "status_code", None) or getattr(exc, "code", None)
    message = str(exc).upper()
    return (
        status in {403, 404, 408, 429, 500, 502, 503, 504}
        or any(f"({code})" in message for code in (403, 404, 408, 429, 500, 502, 503, 504))
        or isinstance(exc, (httpx.TransportError, URLError, TimeoutError))
        or "COULD NOT REACH GEMINI" in message
    )


def _is_invalid_api_key_error(exc: Exception) -> bool:
    """A bad credential cannot be fixed by trying another model."""
    message = str(exc).upper()
    return any(marker in message for marker in (
        "API_KEY_INVALID",
        "API KEY NOT VALID",
        "INVALID API KEY",
        "INVALID_API_KEY",
    ))


def _settings(db=None) -> dict:
    """Resolve the admin-saved provider first, then fall back to environment keys."""
    if db is not None:
        return provider_config.get_provider_config(db)
    if GROQ_API_KEY:
        return {"provider": "groq", "api_key": GROQ_API_KEY, "model": GROQ_MODEL, "fallback_models": [], "configured": True}
    return {"provider": "gemini", "api_key": GEMINI_API_KEY, "model": GEMINI_MODEL, "fallback_models": list(GEMINI_FALLBACK_MODELS), "configured": bool(GEMINI_API_KEY)}


def is_configured(db=None) -> bool:
    """Report whether the selected AI provider has a credential available."""
    return bool(_settings(db).get("api_key"))


def get_client(api_key: Optional[str] = None):
    """Create a Groq client lazily so Gemini-only installations remain usable."""
    try:
        from groq import Groq
    except ImportError as exc:
        raise RuntimeError("The groq package is not installed. Install project requirements to use Groq.") from exc
    key = api_key or GROQ_API_KEY
    if not key:
        raise RuntimeError("Groq API key is not configured.")
    return Groq(api_key=key)


def chat(
    messages: list[dict],
    *,
    temperature: float = 0.4,
    max_tokens: int = 1024,
    tools: Optional[list] = None,
    tool_choice: Optional[str] = None,
    db=None,
    provider: Optional[str] = None,
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    fallback_models: Optional[list[str]] = None,
    api_key_override: Optional[str] = None,
    model_override: Optional[str] = None,
) -> dict:
    """Call configured Groq or Gemini provider and normalize tool calls for the agent."""
    config = _settings(db)
    selected_provider = provider or config.get("provider") or "gemini"
    selected_key = api_key_override or api_key or config.get("api_key") or (GROQ_API_KEY if selected_provider == "groq" else GEMINI_API_KEY)
    selected_model = model_override or model or config.get("model") or (GROQ_MODEL if selected_provider == "groq" else GEMINI_DEFAULT_MODEL)
    selected_fallbacks = fallback_models if fallback_models is not None else config.get("fallback_models", [])
    if not selected_key:
        raise RuntimeError(f"{selected_provider.title()} API key is not configured.")

    if selected_provider == "gemini":
        if selected_model == "auto":
            candidates = _auto_candidates(db, api_key_override=selected_key, configured=selected_fallbacks)
        else:
            live_candidates = _auto_candidates(
                db,
                api_key_override=selected_key,
                configured=[selected_model, *(selected_fallbacks or [])],
            )
            candidates = list(dict.fromkeys([selected_model, *live_candidates, *GEMINI_FALLBACK_MODELS]))
        failures = []
        for candidate in candidates[:3]:
            try:
                result = _gemini_chat(messages, api_key=selected_key, model=candidate, temperature=temperature, max_tokens=max_tokens, tools=tools)
                if candidate != selected_model:
                    logger.warning("Gemini model %s failed; fallback %s succeeded", selected_model, candidate)
                result["provider"] = "gemini"
                return result
            except Exception as exc:
                failures.append(f"{candidate}: {exc}")
                if _is_invalid_api_key_error(exc):
                    raise RuntimeError("Google rejected the Gemini API key. Paste a valid key from Google AI Studio and retry.") from exc
                if not _retryable_model_error(exc):
                    raise RuntimeError("Gemini could not complete the request.") from exc
                logger.warning("Gemini model %s failed; trying the next configured fallback", candidate)
        raise RuntimeError("All configured Gemini models failed. " + " | ".join(failures))

    if selected_provider != "groq":
        raise RuntimeError("Unsupported AI provider.")
    client = get_client(selected_key)
    kwargs = {"model": selected_model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
    if tools:
        kwargs["tools"] = tools
        kwargs["tool_choice"] = tool_choice or "auto"
    try:
        response = client.chat.completions.create(**kwargs)
    except Exception as exc:
        error = str(exc)
        if "tool_use_failed" in error or "Failed to call a function" in error:
            import re
            match = re.search(r"<function=(\w+)\s*(\{.*?\})\s*</?function>?", error)
            if match:
                try:
                    json.loads(match.group(2))
                    return {"role": "assistant", "content": "", "tool_calls": [{"id": f"recovered_{match.group(1)}", "type": "function", "function": {"name": match.group(1), "arguments": match.group(2)}}], "provider": "groq", "model": selected_model}
                except Exception:
                    pass
            kwargs.pop("tools", None)
            kwargs.pop("tool_choice", None)
            response = client.chat.completions.create(**kwargs)
        else:
            raise
    msg = response.choices[0].message
    return {
        "role": msg.role, "content": msg.content or "", "provider": "groq", "model": selected_model,
        "tool_calls": [{"id": call.id, "type": call.type, "function": {"name": call.function.name, "arguments": call.function.arguments}} for call in (msg.tool_calls or [])],
    }


def stream_chat(messages: list[dict], *, temperature: float = 0.5, db=None, provider=None, api_key=None, model=None) -> Iterable[str]:
    """Yield a provider response as text chunks (Gemini returns one native response)."""
    config = _settings(db)
    selected_provider = provider or config.get("provider")
    if selected_provider == "groq":
        client = get_client(api_key or config.get("api_key"))
        stream = client.chat.completions.create(model=model or config.get("model") or GROQ_MODEL, messages=messages, temperature=temperature, stream=True)
        for chunk in stream:
            text = chunk.choices[0].delta.content
            if text:
                yield text
        return
    response = chat(messages, temperature=temperature, db=db, provider=selected_provider, api_key=api_key, model=model)
    if response.get("content"):
        yield response["content"]
