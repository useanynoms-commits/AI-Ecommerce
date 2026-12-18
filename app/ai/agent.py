"""LangGraph-style tool-calling agent for Shopwave's customer support assistant.

A lightweight ReAct loop on top of Groq's tool-calling API. We avoid a hard
dependency on LangGraph itself so the project stays a one-`pip install` setup
on Windows.

Tools exposed to the model:
  - search_products(query, limit)      semantic catalog search
  - get_product(product_id)            full product detail
  - check_stock(product_id)            quick availability check
  - list_categories()                  what kinds of products we sell
  - recommend_for_user(limit)          personalised picks for the logged-in user
  - get_my_orders()                    order history with tracking + status
  - track_order(order_id)              status + tracking for a single order
  - apply_coupon_info(code)            explain whether a coupon is valid
  - get_faq(topic)                     shipping/returns/payment/sizing/contact
"""
import json
import re
from datetime import datetime

from sqlalchemy import func

from app.models import models
from app.ai import llm, rag


SYSTEM_PROMPT = """You are the store's AI shopping assistant. Be transparent, warm, professional, and concise. Never claim to be a human employee.

## Your responsibilities
  - Help customers discover and compare products (tools: search_products, recommend_for_user, get_product).
- Check live inventory before making promises (tool: check_stock).
- Look up orders and tracking info (tools: get_my_orders, track_order).
- Validate and explain discount codes (tool: apply_coupon_info).
- Answer questions about shipping, returns, payment, sizing, warranty, account, and privacy (tool: get_faq).
  - Help customers browse the catalogue (tool: list_categories).
  - Do not invent shipping, returns, warranties, payment methods, contact addresses, or store policies. Use only confirmed app data; otherwise say the store owner has not configured that information yet.

## How you communicate
- Write like a human: natural sentence rhythm, contractions ("you'll", "I've", "let's"), occasional friendly asides.
- DO NOT use emojis, exclamation marks every line, or canned phrases like "Great question!" or "I'd be happy to help!". Real support agents don't talk like that.
- Be clear that you are an AI shopping assistant if the customer asks what you are.
- Keep replies focused and concise — usually 2-4 short sentences. Use a short bulleted list only when comparing several items.
- When you reference a product, format it as **[Product Name](#id)** so the customer can tap through. Quote the listed price and note stock status.
- If you're not certain about something, say so plainly and offer to look it up or escalate to email.

## Hard rules
1. ALWAYS call the relevant tool before stating facts about products, stock, orders, coupons or policies unless a system message includes live catalog memory retrieved from this store's catalog index. Never guess.
2. For shipping, returns, payment, sizing, warranty etc. — always call get_faq first, even if you think you know the answer.
3. If the customer isn't signed in and asks about their orders, politely ask them to sign in.
4. If a tool returns an error, apologise briefly and offer an alternative path (e.g. "I couldn't pull up that order — could you double-check the number, or I can look at all your recent orders if you sign in?").
5. Do not claim a payment has succeeded unless a verified order record says it has. Never ask a customer to enter card details in chat.
6. Never expose internal database ids or session ids in conversation. Order numbers are fine.
"""


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_products",
            "description": "Semantic search the product catalog. Use whenever the user describes what they want or asks for gift ideas / recommendations / 'something for X'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Natural-language description of what the user is looking for."},
                    "limit": {"type": "integer", "default": 5, "minimum": 1, "maximum": 10},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_product",
            "description": "Fetch full details of a single product by its numeric id.",
            "parameters": {
                "type": "object",
                "properties": {"product_id": {"type": "integer"}},
                "required": ["product_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_stock",
            "description": "Check how many units of a product are currently in stock.",
            "parameters": {
                "type": "object",
                "properties": {"product_id": {"type": "integer"}},
                "required": ["product_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_categories",
            "description": "List the product categories the store offers, so you can suggest browsing options.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "recommend_for_user",
            "description": "Get personalised recommendations for the CURRENTLY LOGGED-IN user, based on their searches, views and past purchases. Use when the user asks 'what should I buy?' or 'recommend something for me'.",
            "parameters": {
                "type": "object",
                "properties": {"limit": {"type": "integer", "default": 5, "minimum": 1, "maximum": 10}},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_my_orders",
            "description": "Return up to 10 of the current authenticated user's most recent orders with status and tracking.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "track_order",
            "description": "Look up a single order by its numeric order_id and return status, tracking number, ETA and items.",
            "parameters": {
                "type": "object",
                "properties": {"order_id": {"type": "integer"}},
                "required": ["order_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "apply_coupon_info",
            "description": "Explain whether a coupon code is valid, how much it saves, and any restrictions (min order, expiry, uses remaining).",
            "parameters": {
                "type": "object",
                "properties": {"code": {"type": "string"}},
                "required": ["code"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_faq",
            "description": "Look up the store's policy answer for a topic. Use for shipping, returns, payment, sizing, contact, or general 'about us' questions.",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "enum": [
                            "shipping",
                            "returns",
                            "payment",
                            "sizing",
                            "warranty",
                            "contact",
                            "account",
                            "privacy",
                            "general",
                        ],
                    }
                },
                "required": ["topic"],
            },
        },
    },
]


FAQS = {
    "shipping": "Shipping rates and delivery windows have not been configured by the store owner yet. Please review the checkout page or contact the store directly before ordering.",
    "returns": "The store owner has not published a return policy yet. Please contact the store before placing an order if returns are important to you.",
    "payment": "Payment is currently unavailable while the store payment provider is being configured. No card details should be entered here.",
    "sizing": "Product-specific dimensions and fit notes appear on each listing when provided. I can look up an item if you share its name.",
    "warranty": "Warranty details have not been configured by the store owner yet. Please contact the store about a specific product.",
    "contact": "A customer support contact has not been configured for this store yet.",
    "account": "You can sign in to review your order history and saved items. Account editing and address book features are not currently available.",
    "privacy": "Please review the store's privacy policy before sharing personal information. A store-specific privacy policy has not been configured yet.",
    "general": "I can help you find products, check listed stock, and review your orders. Store policies and payment settings have not been fully configured yet.",
}

_FAQ_PATTERNS = (
    ("shipping", re.compile(r"\b(ship(?:ping)?|delivery|deliveries)\b", re.I)),
    ("returns", re.compile(r"\b(return|returns|refund|exchange)\b", re.I)),
    ("payment", re.compile(r"\b(payment|payments|pay|card|checkout)\b", re.I)),
    ("sizing", re.compile(r"\b(size|sizing|fit|dimensions)\b", re.I)),
    ("warranty", re.compile(r"\b(warranty|guarantee)\b", re.I)),
    ("contact", re.compile(r"\b(contact|support|email|phone)\b", re.I)),
    ("account", re.compile(r"\b(account|sign.?in|login|password)\b", re.I)),
    ("privacy", re.compile(r"\b(privacy|personal data|data protection)\b", re.I)),
)
_NON_CATALOG_INTENT = re.compile(r"\b(order|tracking|track|coupon|discount|refund|return policy|shipping|delivery|payment|warranty|privacy)\b", re.I)
_CATALOG_INTENT = re.compile(r"\b(find|show|search|looking for|recommend|suggest|need|want|sell|browse|product|products|buy|shop|price|cost|stock|available|in stock)\b", re.I)
_COMPLEX_INTENT = re.compile(r"\b(and|or|under|below|above|between|less|more|compare|versus|vs|budget|cheapest|best|if|also)\b", re.I)


def _fast_faq_answer(user_message: str) -> str | None:
    if _NON_CATALOG_INTENT.search(user_message) and re.search(r"\b(order|track|coupon|discount|product|products)\b", user_message, re.I):
        return None
    matches = [FAQS[topic] for topic, pattern in _FAQ_PATTERNS if pattern.search(user_message)]
    return matches[0] if len(matches) == 1 else None


def _product_sources(products):
    return [
        {"id": p.id, "name": p.name, "price": p.price, "stock": p.stock, "image_url": p.image_url}
        for p in products
    ]


def _run_tool(name: str, args: dict, db, user) -> dict:
    if name == "search_products":
        products = rag.retrieve_products(db, args.get("query", ""), k=args.get("limit", 5), fast=True)
        return {
            "products": [
                {
                    "id": p.id,
                    "name": p.name,
                    "price": p.price,
                    "stock": p.stock,
                    "in_stock": p.stock > 0,
                    "description": (p.description or "")[:200],
                }
                for p in products
            ]
        }

    if name == "get_product":
        p = db.query(models.Product).filter(models.Product.id == args.get("product_id")).first()
        if not p:
            return {"error": "Product not found"}
        return {
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "price": p.price,
            "stock": p.stock,
            "in_stock": p.stock > 0,
            "is_featured": bool(p.is_featured),
        }

    if name == "check_stock":
        p = db.query(models.Product).filter(models.Product.id == args.get("product_id")).first()
        if not p:
            return {"error": "Product not found"}
        return {
            "id": p.id,
            "name": p.name,
            "stock": p.stock,
            "status": (
                "in stock" if p.stock > 5 else
                f"low stock — only {p.stock} left" if p.stock > 0 else
                "out of stock"
            ),
        }

    if name == "list_categories":
        cats = db.query(models.Category).all()
        return {"categories": [{"id": c.id, "name": c.name} for c in cats]}

    if name == "recommend_for_user":
        if not user:
            return {"error": "User not logged in. Suggest they sign in for personalised picks, or call search_products for a generic query instead."}
        limit = max(1, min(int(args.get("limit", 5)), 10))
        # purchase history
        purchased_ids = {
            o.product_id for o in db.query(models.Order)
            .filter(models.Order.user_id == user.id)
            .order_by(models.Order.order_id.desc()).limit(20).all()
        }
        # searches
        searches = [
            s.query for s in db.query(models.SearchHistory)
            .filter(models.SearchHistory.user_id == user.id)
            .order_by(models.SearchHistory.id.desc()).limit(15).all()
            if s.query
        ]
        # views
        viewed_ids = [
            v.product_id for v in db.query(models.ProductView)
            .filter(models.ProductView.user_id == user.id)
            .order_by(models.ProductView.id.desc()).limit(15).all()
        ]
        parts: list[str] = list(searches)
        if purchased_ids:
            past = db.query(models.Product).filter(models.Product.id.in_(list(purchased_ids))).all()
            parts += [f"{p.name} {(p.description or '')[:60]}" for p in past]
        if viewed_ids:
            viewed = db.query(models.Product).filter(models.Product.id.in_(viewed_ids)).all()
            parts += [f"{p.name}" for p in viewed]
        if not parts:
            return {"products": [], "note": "No history yet — fall back to search_products with a generic query, or list_categories."}
        profile = " ".join(parts)[:1500]
        cands = rag.retrieve_products(db, profile, k=limit * 3, fast=True)
        fresh = [c for c in cands if c.id not in purchased_ids][:limit]
        return {
            "products": [
                {"id": p.id, "name": p.name, "price": p.price, "stock": p.stock, "in_stock": p.stock > 0}
                for p in fresh
            ]
        }

    if name == "get_my_orders":
        if not user:
            return {"error": "User is not logged in. Ask them to sign in to view orders."}
        orders = (
            db.query(models.Order)
            .filter(models.Order.user_id == user.id)
            .order_by(models.Order.order_id.desc())
            .limit(10)
            .all()
        )
        if not orders:
            return {"orders": [], "note": "You have no orders yet."}
        out = []
        for o in orders:
            p = db.query(models.Product).filter(models.Product.id == o.product_id).first()
            out.append({
                "order_id": o.order_id,
                "product": p.name if p else f"#{o.product_id}",
                "quantity": o.quantity,
                "status": o.status,
                "payment_status": o.payment_status,
                "tracking_number": o.tracking_number,
                "total_amount": o.total_amount,
                "placed_at": o.created_at.isoformat() if o.created_at else None,
            })
        return {"orders": out}

    if name == "track_order":
        if not user:
            return {"error": "User must be logged in to track orders."}
        o = db.query(models.Order).filter(
            models.Order.order_id == args.get("order_id"),
            models.Order.user_id == user.id,
        ).first()
        if not o:
            return {"error": "Order not found, or it doesn't belong to your account."}
        p = db.query(models.Product).filter(models.Product.id == o.product_id).first()
        eta = None
        if o.created_at and o.status not in ("delivered", "cancelled"):
            from datetime import timedelta
            eta_days = {"pending": 5, "processing": 4, "shipped": 2}.get(o.status, 5)
            eta = (o.created_at + timedelta(days=eta_days)).strftime("%Y-%m-%d")
        return {
            "order_id": o.order_id,
            "product": p.name if p else f"#{o.product_id}",
            "quantity": o.quantity,
            "status": o.status,
            "payment_status": o.payment_status,
            "tracking_number": o.tracking_number or "—",
            "total_amount": o.total_amount,
            "estimated_delivery": eta,
            "placed_at": o.created_at.isoformat() if o.created_at else None,
        }

    if name == "apply_coupon_info":
        code = (args.get("code") or "").strip().upper()
        if not code:
            return {"error": "No code provided."}
        c = db.query(models.Coupon).filter(func.upper(models.Coupon.code) == code).first()
        if not c:
            return {"valid": False, "reason": f"Coupon '{code}' doesn't exist."}
        now = datetime.utcnow()
        if not c.is_active:
            return {"valid": False, "code": c.code, "reason": "This coupon is disabled."}
        if c.expires_at and c.expires_at < now:
            return {"valid": False, "code": c.code, "reason": f"Expired on {c.expires_at.date()}."}
        if c.max_uses is not None and c.times_used >= c.max_uses:
            return {"valid": False, "code": c.code, "reason": "All uses redeemed."}
        return {
            "valid": True,
            "code": c.code,
            "discount_type": c.discount_type,
            "discount_value": c.discount_value,
            "min_order_amount": c.min_order_amount,
            "uses_remaining": (c.max_uses - c.times_used) if c.max_uses else "unlimited",
            "expires_at": c.expires_at.isoformat() if c.expires_at else None,
            "summary": (
                f"{c.discount_value}% off" if c.discount_type == "percent"
                else f"${c.discount_value} off"
            ) + (f" (min order ${c.min_order_amount})" if c.min_order_amount else ""),
        }

    if name == "get_faq":
        return {"answer": FAQS.get(args.get("topic", "general"), FAQS["general"])}

    return {"error": f"Unknown tool {name}"}


def run_agent(user_message: str, history: list[dict], db, user=None, llm_options=None) -> dict:
    """Run the ReAct-style loop. Returns {'reply': str, 'sources': [products]}.

    `history` is a list of {role, content} dicts already trimmed to last N turns.
    """
    faq_answer = _fast_faq_answer(user_message)
    if faq_answer:
        return {"reply": faq_answer, "sources": []}

    # Search even when the customer only names an item, such as "some tshirts".
    # Complex requests retain tool access for follow-up searches and comparisons.
    products = []
    if not _NON_CATALOG_INTENT.search(user_message):
        products = rag.retrieve_products(db, user_message, k=8, fast=True)
        if products and not _COMPLEX_INTENT.search(user_message) and len(user_message.split()) <= 12:
            context = rag.format_product_context(products[:5])
            catalog_prompt = (
                SYSTEM_PROMPT
                + "\n\n## Retrieved local catalog memory\n"
                + context
                + "\nUse these live catalog records to answer directly. Do not call tools for this request. "
                + "Only mention the listed products, prices, and stock; keep the answer concise."
            )
            messages = [
                {"role": "system", "content": catalog_prompt},
                *history[-6:],
                {"role": "user", "content": user_message},
            ]
            try:
                out = llm.chat(messages, temperature=0.2, max_tokens=512, **(llm_options or {}))
                reply = out.get("content")
            except RuntimeError:
                reply = None
            if not reply:
                reply = "Here are matching catalog items:\n" + "\n".join(
                    f"- [{p.name}](#{p.id}) — ₹{p.price}, {'in stock' if p.stock > 0 else 'out of stock'}"
                    for p in products[:5]
                )
            return {"reply": reply, "sources": _product_sources(products[:5])}

    auth_note = f"\n\n[Context: user is logged in as {user.email} (id={user.id}).]" if user else "\n\n[Context: user is anonymous.]"
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT + auth_note + (
            "\n\nRetrieved catalog records for this request:\n" + rag.format_product_context(products)
            if products else ""
        )},
        *history[-6:],
        {"role": "user", "content": user_message},
    ]
    sources = _product_sources(products)
    llm_options = llm_options or {}

    for _ in range(5):  # max tool-call iterations
        out = llm.chat(messages, tools=TOOLS, tool_choice="auto", temperature=0.3, **llm_options)
        tool_calls = out.get("tool_calls") or []

        if not tool_calls:
            return {"reply": out["content"] or "I'm not sure how to help with that — could you rephrase?", "sources": list({s["id"]: s for s in sources}.values())[:8]}

        # Append the assistant turn that requested tool calls
        messages.append({
            "role": "assistant",
            "content": out["content"] or "",
            "tool_calls": tool_calls,
        })

        for tc in tool_calls:
            name = tc["function"]["name"]
            try:
                args = json.loads(tc["function"]["arguments"] or "{}")
            except json.JSONDecodeError:
                args = {}
            result = _run_tool(name, args, db, user)
            if name in ("search_products", "recommend_for_user") and result.get("products"):
                sources.extend(result["products"])
            messages.append({
                "role": "tool",
                "tool_call_id": tc["id"],
                "name": name,
                "content": json.dumps(result),
            })

    # Out of iterations - ask for a final summary
    final = llm.chat(messages, temperature=0.3, **llm_options)
    # Dedupe sources by id while preserving order
    seen = set()
    deduped = []
    for s in sources:
        if s.get("id") in seen:
            continue
        seen.add(s.get("id"))
        deduped.append(s)
    return {"reply": final["content"] or "Sorry, I couldn't complete that request.", "sources": deduped[:6]}
