"""Retrieval helpers used by the chatbot for grounded answers (RAG)."""
import re

from app.models import models
from app.ai import catalog_memory, embeddings


def retrieve_products(db, query: str, k: int = 5, *, fast: bool = False):
    """Retrieve from the warm catalog memory first; use vectors only when needed."""
    # Search a wider in-memory candidate set before applying customer constraints.
    hits = catalog_memory.search(db, query, k=max(k * 4, 20))
    if not hits and not fast:
        hits = embeddings.search(db, query, k=k)
    if not hits:
        return []
    id_to_score = {pid: s for pid, s in hits}
    products = (
        db.query(models.Product)
        .filter(models.Product.id.in_(list(id_to_score.keys())))
        .all()
    )
    ceiling = re.search(r"\b(?:under|below|less than|up to|at most)\s*(?:₹|rs\.?|inr|\$)?\s*([\d,]+(?:\.\d+)?)", query, re.I)
    if ceiling:
        max_price = float(ceiling.group(1).replace(",", ""))
        products = [p for p in products if float(p.price or 0) <= max_price]
    if re.search(r"\b(?:in stock|available now)\b", query, re.I):
        products = [p for p in products if (p.stock or 0) > 0]
    products.sort(key=lambda p: (-id_to_score.get(p.id, 0), p.id))
    return products[:max(1, min(k, 40))]


def format_product_context(products) -> str:
    if not products:
        return "(no matching products in catalog)"
    lines = []
    for p in products:
        lines.append(
            f"- [#{p.id}] {p.name} | ₹{p.price} | stock {p.stock} | "
            f"{(p.description or '')[:300]}"
        )
    return "\n".join(lines)
