"""AI endpoints: chatbot, recommendations, semantic search, AI description gen, vector index admin."""
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import models
from app.schemas import schemas
from app.routers.Oauth2 import getCurrentUser, require_roles, verifyToken
from app.ai import llm, embeddings, rag, agent, provider_config

router = APIRouter(prefix="/api/ai", tags=["AI"])


def _optional_user(request: Request, db: Session = Depends(get_db)):
    """Like getCurrentUser but returns None when no/invalid token (for anonymous chat)."""
    auth = request.headers.get("Authorization", "")
    if not auth.lower().startswith("bearer "):
        return None
    token = auth.split(" ", 1)[1].strip()
    if not token:
        return None
    try:
        data = verifyToken(token, HTTPException(status_code=401, detail="bad token"))
        return db.query(models.User).filter(models.User.id == data.id).first()
    except Exception:
        return None


@router.get("/status")
def status(db: Session = Depends(get_db)):
    config = provider_config.get_provider_config(db)
    return {
        "llm_configured": bool(config["configured"]),
        "provider": config["provider"] if config["configured"] else None,
        "model": config["model"],
    }


def _gemini_setup_error(exc: Exception, api_key: str = "") -> str:
    """Give admins actionable provider errors without echoing their credential."""
    detail = str(exc).replace(api_key, "[redacted]")[:900]
    if "Could not reach Gemini" in detail or "timed out" in detail.lower():
        guidance = "The backend could not reach Google. Check the server's internet connection and firewall."
    elif "429" in detail or "RESOURCE_EXHAUSTED" in detail:
        guidance = "Google reports a quota or rate limit. Check Gemini API usage and retry after the limit resets."
    elif "403" in detail or "PERMISSION_DENIED" in detail or "API_KEY_INVALID" in detail:
        guidance = "Google rejected this key or its project access. Check that the key is valid and the Generative Language API is enabled for its project."
    elif "401" in detail or "UNAUTHENTICATED" in detail:
        guidance = "Google rejected the API key. Create or copy a valid Gemini API key and try again."
    elif "404" in detail or "NOT_FOUND" in detail:
        guidance = "Google could not serve this model for the API key's project. Choose another listed Gemini model or Auto."
    else:
        guidance = "The Gemini connection check failed. Verify the key, model access, quota, and server network."
    return f"{guidance} Details: {detail}"


class AIProviderSettings(BaseModel):
    gemini_model: str = Field(default="auto", max_length=120)
    gemini_api_key: str = ""
    clear_gemini_key: bool = False


class AIProviderSetup(BaseModel):
    provider: str = Field(pattern="^(groq|gemini)$")
    api_key: str = Field(default="", max_length=500)
    model: str = Field(default="", max_length=120)
    fallback_models: list[str] = Field(default_factory=list, max_length=8)


@router.get("/settings")
def get_ai_settings(db: Session = Depends(get_db), _=Depends(require_roles("admin"))):
    return provider_config.public_config(db)


def _llm_options(db: Session):
    return provider_config.llm_options(db)


@router.get("/provider-config")
def provider_config_status(db: Session = Depends(get_db), _=Depends(require_roles("admin", "seller"))):
    config = provider_config.get_provider_config(db)
    result = {key: config[key] for key in ("configured", "provider", "model", "fallback_models", "key_saved")}
    result["connection_verified"] = False
    return result


@router.post("/provider-config")
def save_provider_config(payload: AIProviderSetup, db: Session = Depends(get_db), _=Depends(require_roles("admin", "seller"))):
    current = provider_config.get_provider_config(db)
    api_key = payload.api_key.strip() or (current["api_key"] if current["provider"] == payload.provider else "")
    if not api_key:
        raise HTTPException(422, f"Paste your {payload.provider.title()} API key to test the connection.")

    model = payload.model.strip() or (llm.GEMINI_DEFAULT_MODEL if payload.provider == "gemini" else llm.GROQ_MODEL)
    fallbacks = list(dict.fromkeys(item.strip() for item in payload.fallback_models if item.strip() and item.strip() != model))
    if payload.provider == "gemini" and not fallbacks:
        fallbacks = list(llm.GEMINI_FALLBACK_MODELS)

    try:
        result = llm.chat(
            [{"role": "system", "content": "Reply with the single word READY."}, {"role": "user", "content": "Connection check."}],
            provider=payload.provider,
            api_key=api_key,
            model=model,
            fallback_models=fallbacks,
            max_tokens=128,
            temperature=0,
        )
        if not result.get("content"):
            raise RuntimeError("The provider returned no text.")
        tested_model = result.get("model", model)
        saved = provider_config.save_provider_config(
            db, provider=payload.provider, model=model, fallback_models=fallbacks, api_key=api_key,
        )
    except Exception as exc:
        detail = str(exc).replace(api_key, "[redacted]")[:900]
        if "Could not reach Gemini" in detail or "timed out" in detail.lower():
            guidance = "The backend could not reach Google. Check the server internet connection and firewall."
        elif "429" in detail or "RESOURCE_EXHAUSTED" in detail:
            guidance = "The provider reports a quota or rate limit. Check its usage dashboard and retry after the limit resets."
        elif "403" in detail or "PERMISSION_DENIED" in detail or "API_KEY_INVALID" in detail:
            guidance = "The provider rejected this key or project access. Verify the key and enable the required API."
        elif "rejected the Gemini API key" in detail:
            guidance = "Google rejected this Gemini API key. Copy a valid key from Google AI Studio and try again."
        elif "401" in detail or "UNAUTHENTICATED" in detail:
            guidance = "The provider rejected the API key. Copy a valid key and try again."
        elif "404" in detail or "NOT_FOUND" in detail:
            guidance = "The provider could not serve this model. Choose another listed model or Auto."
        elif "SECRET_KEY" in detail or "AI_CONFIG_ENCRYPTION_KEY" in detail:
            guidance = "The server could not encrypt the key. Configure its encryption secret and restart the API."
        else:
            guidance = "The provider connection check failed. Verify the API key, model access, quota, and server network."
        raise HTTPException(400, f"{guidance} Details: {detail}") from exc

    return {
        "configured": saved["configured"], "provider": saved["provider"], "model": saved["model"],
        "fallback_models": saved["fallback_models"], "model_used_for_test": tested_model,
        "key_saved": True, "connection_verified": True,
        "message": "Connection verified and key encrypted on the server.",
    }


@router.delete("/provider-config")
def delete_provider_config(db: Session = Depends(get_db), _=Depends(require_roles("admin", "seller"))):
    provider_config.clear_provider_config(db)
    return {"configured": False, "key_saved": False}


@router.get("/settings/models")
def list_ai_models(db: Session = Depends(get_db), _=Depends(require_roles("admin"))):
    """List Gemini generation models from Google's API without exposing the key."""
    try:
        return {"models": llm.list_models(db)}
    except Exception as exc:
        raise HTTPException(502, f"Could not load Gemini models: {type(exc).__name__}") from exc


@router.put("/settings")
def update_ai_settings(payload: AIProviderSettings, db: Session = Depends(get_db), _=Depends(require_roles("admin"))):
    if not payload.gemini_model.strip():
        raise HTTPException(422, "Choose Auto or a Gemini model.")

    # Validate credentials and the selected model before persisting them. This prevents
    # a bad key from being saved and immediately showing as a connected provider.
    api_key = payload.gemini_api_key.strip()
    if not api_key and not payload.clear_gemini_key:
        api_key = provider_config.read_config(db)["keys"].get("gemini", "")
    connection_test = None
    if api_key:
        try:
            result = llm.chat(
                [{"role": "user", "content": "Reply with the single word READY."}],
                db=db,
                provider="gemini",
                api_key_override=api_key,
                model_override=payload.gemini_model.strip(),
                max_tokens=20,
                temperature=0,
            )
            connection_test = {
                "ok": True,
                "provider": "gemini",
                "model": result.get("model"),
                "reply": result.get("content", "")[:80],
            }
        except Exception as exc:
            raise HTTPException(400, _gemini_setup_error(exc, api_key)) from exc

    provider_config.save_config(
        db,
        model=payload.gemini_model,
        api_key=payload.gemini_api_key,
        clear_key=payload.clear_gemini_key,
    )
    return {**provider_config.public_config(db), "connection_test": connection_test}


@router.post("/settings/test")
def test_ai_settings(db: Session = Depends(get_db), _=Depends(require_roles("admin"))):
    if not llm.is_configured(db):
        raise HTTPException(400, "Configure at least one provider key first.")
    try:
        result = llm.chat([{"role": "user", "content": "Reply with the single word READY."}], db=db, max_tokens=20, temperature=0)
        return {"ok": True, "provider": result.get("provider"), "model": result.get("model"), "reply": result.get("content", "")[:80]}
    except Exception as exc:
        raise HTTPException(502, str(exc)) from exc


# ---------- CHATBOT ----------
@router.post("/chat", response_model=schemas.ChatResponse)
def chat(
    payload: schemas.ChatRequest,
    db: Session = Depends(get_db),
    user=Depends(_optional_user),
):
    options = _llm_options(db)
    if not options:
        raise HTTPException(503, "AI is not configured. Ask the store administrator to set a provider key in Admin Studio.")

    session_id = payload.session_id or str(uuid.uuid4())

    # Load last 10 messages for this session (per-session, not per-user, so anonymous works)
    prior = (
        db.query(models.ChatMessage)
        .filter(models.ChatMessage.session_id == session_id)
        .order_by(models.ChatMessage.id.desc())
        .limit(20)
        .all()
    )
    history = [{"role": m.role, "content": m.content} for m in reversed(prior) if m.role in ("user", "assistant")]

    # Persist user message
    db.add(models.ChatMessage(
        user_id=user.id if user else None,
        session_id=session_id,
        role="user",
        content=payload.message,
    ))
    db.commit()

    try:
        result = agent.run_agent(payload.message, history, db, user, llm_options=options)
    except RuntimeError:
        raise HTTPException(503, "The AI provider could not complete this request. Please try again later.")

    db.add(models.ChatMessage(
        user_id=user.id if user else None,
        session_id=session_id,
        role="assistant",
        content=result["reply"],
    ))
    db.commit()

    return {
        "session_id": session_id,
        "reply": result["reply"],
        "sources": result.get("sources", []),
    }


# ---------- SEMANTIC SEARCH ----------
@router.post("/semantic-search", response_model=list[schemas.ProductRead])
def semantic_search(
    payload: schemas.SemanticSearchRequest,
    request: Request,
    db: Session = Depends(get_db),
    user=Depends(_optional_user),
):
    results = rag.retrieve_products(db, payload.query, k=payload.limit)
    # log
    try:
        sid = request.headers.get("X-Session-Id")
        db.add(models.SearchHistory(
            user_id=user.id if user else None,
            session_id=sid,
            query=(payload.query or "")[:200],
            result_count=len(results),
        ))
        db.commit()
    except Exception:
        db.rollback()
    return results


# ---------- RECOMMENDATIONS ----------
@router.get("/recommendations", response_model=list[schemas.ProductRead])
def recommendations(
    request: Request,
    limit: int = 8,
    db: Session = Depends(get_db),
    user=Depends(_optional_user),
):
    """Hybrid recommender blending purchases + searches + product views.

    Strategy:
      1. Gather signals (purchases, recent searches, recent views).
      2. Build a 'taste profile' string from them.
      3. Semantically retrieve similar products, filter out already-purchased.
      4. Fall back to featured / newest when there's no signal.
    """
    sid = request.headers.get("X-Session-Id")
    purchased_ids: set[int] = set()
    profile_parts: list[str] = []

    if user:
        orders = (
            db.query(models.Order)
            .filter(models.Order.user_id == user.id)
            .order_by(models.Order.order_id.desc())
            .limit(20)
            .all()
        )
        purchased_ids = {o.product_id for o in orders}
        if purchased_ids:
            past = (
                db.query(models.Product)
                .filter(models.Product.id.in_(list(purchased_ids)))
                .all()
            )
            profile_parts += [f"{p.name} {(p.description or '')[:80]}" for p in past]

    # Search history (user OR session)
    sh_q = db.query(models.SearchHistory).order_by(models.SearchHistory.id.desc())
    if user:
        sh_q = sh_q.filter(models.SearchHistory.user_id == user.id)
    elif sid:
        sh_q = sh_q.filter(models.SearchHistory.session_id == sid)
    else:
        sh_q = None
    if sh_q is not None:
        recent_searches = sh_q.limit(15).all()
        # weight searches by repeating them
        profile_parts += [s.query for s in recent_searches if s.query]

    # Product views
    pv_q = db.query(models.ProductView).order_by(models.ProductView.id.desc())
    if user:
        pv_q = pv_q.filter(models.ProductView.user_id == user.id)
    elif sid:
        pv_q = pv_q.filter(models.ProductView.session_id == sid)
    else:
        pv_q = None
    viewed_ids: set[int] = set()
    if pv_q is not None:
        recent_views = pv_q.limit(20).all()
        viewed_ids = {v.product_id for v in recent_views}
        if viewed_ids:
            viewed = (
                db.query(models.Product)
                .filter(models.Product.id.in_(list(viewed_ids)))
                .all()
            )
            profile_parts += [f"{p.name} {(p.description or '')[:60]}" for p in viewed]

    # Empty signal -> featured / newest
    if not profile_parts:
        featured = (
            db.query(models.Product)
            .filter(models.Product.is_featured.is_(True))
            .limit(limit)
            .all()
        )
        if featured:
            return featured
        return db.query(models.Product).order_by(models.Product.created_at.desc()).limit(limit).all()

    profile = " ".join(profile_parts)[:1500]
    candidates = rag.retrieve_products(db, profile, k=limit * 4)
    # exclude things they've already bought; lightly de-prioritise recently viewed by appending at end
    fresh = [p for p in candidates if p.id not in purchased_ids and p.id not in viewed_ids]
    seen = [p for p in candidates if p.id in viewed_ids and p.id not in purchased_ids]
    ordered = fresh + seen
    if not ordered:
        return db.query(models.Product).order_by(models.Product.created_at.desc()).limit(limit).all()
    return ordered[:limit]


@router.get("/related/{product_id}", response_model=list[schemas.ProductRead])
def related_products(product_id: int, limit: int = 6, db: Session = Depends(get_db)):
    p = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not p:
        raise HTTPException(404, "Product not found")
    text = f"{p.name} {p.description or ''}"
    results = rag.retrieve_products(db, text, k=limit + 1)
    return [r for r in results if r.id != product_id][:limit]


# ---------- AI DESCRIPTION GENERATOR ----------
@router.post("/generate-description", response_model=schemas.AIDescriptionResponse)
def generate_description(
    payload: schemas.AIDescriptionRequest,
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin", "seller")),
):
    options = provider_config.llm_options(db)
    if not options:
        raise HTTPException(503, "AI not configured. Set a provider key in Admin Studio or the server environment.")
    prompt = f"""Write a compelling, concise product description (3-4 sentences, ~60 words) for an e-commerce listing.

Product name: {payload.name}
Category: {payload.category or 'general'}
Keywords / features: {payload.keywords or 'none provided'}

Tone: friendly, confident, benefit-focused. Do NOT use markdown or headings. No emojis. Just the description text."""
    out = llm.chat(
        [
            {"role": "system", "content": "You are an expert e-commerce copywriter."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
        max_tokens=200,
        **options,
    )
    return {"description": out["content"].strip()}


# ---------- VECTOR INDEX ADMIN ----------
@router.post("/reindex")
def reindex(
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin")),
):
    count = embeddings.build_index(db)
    return {"indexed": count}

