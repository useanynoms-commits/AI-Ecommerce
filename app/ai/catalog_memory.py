"""A tiny, process-local memory map for fast product retrieval.

The map stores only searchable catalog text and product IDs. Live product facts
are fetched from the database after retrieval, so stock and prices stay current.
"""
from __future__ import annotations

import math
import re
import threading
import time
from collections import Counter, defaultdict

from sqlalchemy import event
from sqlalchemy.orm import Session

from app.models import models


_TOKEN_RE = re.compile(r"[a-z0-9]+")
_NORMALIZE = {
    "tshirt": "shirt", "tshirts": "shirt", "tee": "shirt", "tees": "shirt",
    "shirts": "shirt", "pant": "pants", "trousers": "pants", "jeans": "pants",
    "hoodies": "hoodie", "sneakers": "shoe", "shoes": "shoe",
    "headphones": "headphone", "earbuds": "earbud", "bags": "bag",
    "laptops": "laptop", "watches": "watch",
}
_STOP = {
    "a", "an", "and", "are", "about", "any", "best", "buy", "can", "do", "for",
    "find", "get", "good", "great", "have", "i", "in", "is", "it", "looking",
    "me", "my", "of", "on", "or", "please", "product", "products", "recommend",
    "search", "show", "some", "suggest", "the", "these", "this", "to", "want", "with",
}
_SYNONYMS = {
    "pants": ("trousers", "jeans", "denim", "chinos", "joggers"),
    "shirt": ("tee", "tshirt", "polo", "henley"),
    "hoodie": ("sweatshirt", "sweater"),
    "shoe": ("sneaker", "boot", "trainer", "loafer"),
    "sneaker": ("shoe", "trainer"),
    "headphone": ("earbud",),
    "earbud": ("headphone",),
    "bag": ("backpack", "tote"),
    "backpack": ("bag",),
}

_LOCK = threading.RLock()
_REFRESH_LOCK = threading.Lock()
_DOCS: list[dict] = []
_DOCS_BY_ID: dict[int, dict] = {}
_POSTINGS: dict[str, set[int]] = {}
_DOC_FREQ: dict[str, int] = {}
_BUILT_AT = 0.0
_TTL_SECONDS = 30.0


def _tokens(value: str) -> list[str]:
    value = re.sub(r"\bt[\s-]+shirts?\b", "shirt", (value or "").lower())
    return [_NORMALIZE.get(token, token) for token in _TOKEN_RE.findall(value) if token not in _STOP]


def refresh(db) -> int:
    """Rebuild the searchable map from current catalog rows."""
    with _REFRESH_LOCK:
        products = db.query(models.Product).all()
        categories = {category.id: category.name for category in db.query(models.Category).all()}
        docs = []
        postings: dict[str, set[int]] = defaultdict(set)
        doc_freq: Counter[str] = Counter()

        for product in products:
            name = product.name or ""
            category = categories.get(product.category, "")
            description = product.description or ""
            fields = {
                "name": Counter(_tokens(name)),
                "category": Counter(_tokens(category)),
                "description": Counter(_tokens(description[:1200])),
            }
            doc = {"id": product.id, "name": name.lower(), "category": category.lower(), "fields": fields}
            docs.append(doc)
            all_terms = set().union(*(field.keys() for field in fields.values()))
            for term in all_terms:
                postings[term].add(product.id)
                doc_freq[term] += 1

        with _LOCK:
            global _DOCS, _DOCS_BY_ID, _POSTINGS, _DOC_FREQ, _BUILT_AT
            _DOCS = docs
            _DOCS_BY_ID = {doc["id"]: doc for doc in docs}
            _POSTINGS = dict(postings)
            _DOC_FREQ = dict(doc_freq)
            _BUILT_AT = time.monotonic()
        return len(docs)


def invalidate() -> None:
    with _LOCK:
        global _BUILT_AT
        _BUILT_AT = 0.0


def _mark_catalog_mutations(session, flush_context, instances) -> None:
    changed = any(
        isinstance(item, (models.Product, models.Category))
        for item in (*session.new, *session.dirty, *session.deleted)
    )
    if changed:
        session.info["catalog_memory_changed"] = True


def _refresh_after_commit(session) -> None:
    if session.info.pop("catalog_memory_changed", False):
        invalidate()


def _clear_after_rollback(session) -> None:
    session.info.pop("catalog_memory_changed", None)


# Product and category changes from admin routes, scripts, and other database
# sessions all mark this process-local index stale. The next RAG lookup rebuilds it.
event.listen(Session, "before_flush", _mark_catalog_mutations)
event.listen(Session, "after_commit", _refresh_after_commit)
event.listen(Session, "after_rollback", _clear_after_rollback)


def search(db, query: str, k: int = 5) -> list[tuple[int, float]]:
    """Return field-weighted BM25-like matches from the in-memory catalog."""
    if time.monotonic() - _BUILT_AT > _TTL_SECONDS:
        refresh(db)

    with _LOCK:
        docs = _DOCS
        by_id = _DOCS_BY_ID
        postings = _POSTINGS
        doc_freq = _DOC_FREQ

    query_terms = _tokens(query)
    if not query_terms:
        return []

    expanded: list[tuple[str, float]] = []
    seen: set[str] = set()
    for term in query_terms:
        if term not in seen:
            expanded.append((term, 1.0))
            seen.add(term)
        for synonym in _SYNONYMS.get(term, ()):
            if synonym not in seen:
                expanded.append((synonym, 0.55))
                seen.add(synonym)

    candidate_ids: set[int] = set()
    for term, _ in expanded:
        candidate_ids.update(postings.get(term, ()))
    if not candidate_ids:
        return []

    count = max(len(docs), 1)
    scores: dict[int, float] = {}
    field_weights = {"name": 4.0, "category": 3.0, "description": 1.0}
    for product_id in candidate_ids:
        doc = by_id.get(product_id)
        if not doc:
            continue
        score = 0.0
        for term, query_weight in expanded:
            df = doc_freq.get(term, 0)
            if not df:
                continue
            idf = math.log(1.0 + (count - df + 0.5) / (df + 0.5))
            for field, weight in field_weights.items():
                frequency = doc["fields"][field].get(term, 0)
                if frequency:
                    score += query_weight * weight * idf * (frequency / (frequency + 0.8))
        phrase = " ".join(query_terms)
        if phrase and phrase in doc["name"]:
            score += 3.0
        elif phrase and phrase in doc["category"]:
            score += 1.5
        if score > 0:
            scores[product_id] = score

    return sorted(scores.items(), key=lambda item: item[1], reverse=True)[:max(1, k)]
