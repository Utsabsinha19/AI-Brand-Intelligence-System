import hashlib
import time
import math
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from backend.api.schemas import EpisodicMemoryItem, MemoryQueryResultItem

logger = logging.getLogger("agents.memory")


def _blake_index(token: str, dim: int) -> int:
    """Deterministic cross-process feature hashing using BLAKE2b."""
    digest = hashlib.blake2b(token.encode("utf-8"), digest_size=4).digest()
    return int.from_bytes(digest, "little") % dim


def _compute_text_embedding(text: str, dim: int = 64) -> List[float]:
    """
    Computes a deterministic, cross-process L2-normalized feature vector using
    BLAKE2b feature hashing over unigrams, bigrams, and char 3-grams.
    """
    if not text:
        return [0.0] * dim

    tokens = [w.strip(".,!?;:\"'()").lower() for w in text.split() if len(w.strip(".,!?;:\"'()")) > 1]
    if not tokens:
        return [0.0] * dim

    vec = [0.0] * dim

    # 1. Unigrams (primary semantic signal)
    for tok in tokens:
        vec[_blake_index(f"u:{tok}", dim)] += 1.0
        if len(tok) >= 4:
            for i in range(len(tok) - 2):
                vec[_blake_index(f"c:{tok[i:i+3]}", dim)] += 0.25

    # 2. Bigrams for phrase-level context
    for i in range(len(tokens) - 1):
        vec[_blake_index(f"b:{tokens[i]}_{tokens[i+1]}", dim)] += 0.35

    norm = math.sqrt(sum(x * x for x in vec))
    if norm > 0:
        vec = [round(x / norm, 5) for x in vec]
    return vec

def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    """
    Calculates cosine similarity between two normalized vectors:
    Cosine Similarity = (v1 . v2) / (||v1|| * ||v2||)
    """
    if len(v1) != len(v2) or not v1:
        return 0.0
    dot_product = sum(a * b for a, b in zip(v1, v2))
    norm_v1 = math.sqrt(sum(a * a for a in v1))
    norm_v2 = math.sqrt(sum(b * b for b in v2))
    if norm_v1 == 0.0 or norm_v2 == 0.0:
        return 0.0
    sim = dot_product / (norm_v1 * norm_v2)
    return round(float(sim), 4)

class WorkingMemoryBuffer:
    """Fast short-term working memory cache with TTL (1 hour)."""
    def __init__(self, default_ttl_sec: int = 3600):
        self.ttl = default_ttl_sec
        self._store: Dict[str, Dict[str, Any]] = {}

    def set(self, key: str, value: Any):
        self._store[key] = {
            "value": value,
            "expires_at": time.time() + self.ttl
        }

    def get(self, key: str) -> Optional[Any]:
        entry = self._store.get(key)
        if not entry:
            return None
        if time.time() > entry["expires_at"]:
            del self._store[key]
            return None
        return entry["value"]

    def size(self) -> int:
        # Clean expired
        now = time.time()
        self._store = {k: v for k, v in self._store.items() if v["expires_at"] > now}
        return len(self._store)

class VectorEpisodicMemory:
    """
    Vector Episodic Memory Engine (v7.0).
    Stores customer resolution history, retrieves nearest-neighbor complaint resolutions via cosine similarity,
    and guides autonomous remediation when similarity >= 0.88.
    """

    def __init__(self):
        self.working_memory = WorkingMemoryBuffer()
        self._episodic_store: List[Dict[str, Any]] = []
        self._seed_default_episodes()

    def _seed_default_episodes(self):
        """Seeds historical successful resolution episodes."""
        seeds = [
            {
                "memory_id": "mem_seed_001",
                "event_summary": "Customer package arrived damaged and 3 days late order delivery broken box",
                "complaint_type": "logistics_delay",
                "resolution_strategy": "issue_store_credit_15_usd",
                "cost_usd": 15.0,
                "resolved_successfully": True,
                "churn_prevented": True
            },
            {
                "memory_id": "mem_seed_002",
                "event_summary": "Delivery delay package lost in transit carrier courier 5 days late",
                "complaint_type": "logistics_delay",
                "resolution_strategy": "issue_store_credit_20_usd",
                "cost_usd": 20.0,
                "resolved_successfully": True,
                "churn_prevented": True
            },
            {
                "memory_id": "mem_seed_003",
                "event_summary": "Severe product defect hardware device won't turn on power fault screen black",
                "complaint_type": "product_defect",
                "resolution_strategy": "replacement_order_priority_shipping",
                "cost_usd": 85.0,
                "resolved_successfully": True,
                "churn_prevented": True
            },
            {
                "memory_id": "mem_seed_004",
                "event_summary": "Double billed erroneous subscription charge billing error credit card charged twice",
                "complaint_type": "billing_error",
                "resolution_strategy": "immediate_stripe_refund_reversal",
                "cost_usd": 49.0,
                "resolved_successfully": True,
                "churn_prevented": True
            },
            {
                "memory_id": "mem_seed_005",
                "event_summary": "Customer support agent was rude unhelpful hung up phone ticket unanswered",
                "complaint_type": "customer_support",
                "resolution_strategy": "executive_apology_call_with_30_usd_credit",
                "cost_usd": 30.0,
                "resolved_successfully": True,
                "churn_prevented": True
            }
        ]

        for s in seeds:
            emb = _compute_text_embedding(s["event_summary"])
            self._episodic_store.append({**s, "embedding": emb, "created_at": datetime.utcnow()})

    def store_episode(
        self,
        event_summary: str,
        complaint_type: str,
        resolution_strategy: str,
        cost_usd: float,
        resolved_successfully: bool = True,
        churn_prevented: bool = True
    ) -> EpisodicMemoryItem:
        """Stores a new resolution outcome into long-term episodic memory."""
        emb = _compute_text_embedding(event_summary)
        item = EpisodicMemoryItem(
            event_summary=event_summary,
            complaint_type=complaint_type,
            resolution_strategy=resolution_strategy,
            cost_usd=cost_usd,
            resolved_successfully=resolved_successfully,
            churn_prevented=churn_prevented
        )
        self._episodic_store.append({
            "memory_id": item.memory_id,
            "event_summary": item.event_summary,
            "complaint_type": item.complaint_type,
            "resolution_strategy": item.resolution_strategy,
            "cost_usd": item.cost_usd,
            "resolved_successfully": item.resolved_successfully,
            "churn_prevented": item.churn_prevented,
            "embedding": emb,
            "created_at": item.created_at
        })
        return item

    def search_similar(
        self,
        query_text: str,
        complaint_type: Optional[str] = None,
        top_k: int = 3,
        min_similarity: float = 0.50
    ) -> List[MemoryQueryResultItem]:
        """
        Executes vector cosine similarity search over episodic memory.
        Returns top-k most similar historical resolutions.
        """
        query_emb = _compute_text_embedding(query_text)
        scored_episodes = []

        for ep in self._episodic_store:
            if complaint_type and ep["complaint_type"] != complaint_type:
                continue
            sim = cosine_similarity(query_emb, ep["embedding"])
            if sim >= min_similarity:
                scored_episodes.append((sim, ep))

        # Sort descending by similarity score
        scored_episodes.sort(key=lambda x: x[0], reverse=True)

        results = []
        for sim, ep in scored_episodes[:top_k]:
            results.append(
                MemoryQueryResultItem(
                    memory_id=ep["memory_id"],
                    event_summary=ep["event_summary"],
                    complaint_type=ep["complaint_type"],
                    resolution_strategy=ep["resolution_strategy"],
                    cost_usd=ep["cost_usd"],
                    similarity_score=sim,
                    churn_prevented=ep["churn_prevented"]
                )
            )
        return results

    def get_baseline_recommendation(self, query_text: str, threshold: float = 0.88) -> Optional[Dict[str, Any]]:
        """
        Retrieves recommended baseline strategy if an episodic match >= threshold is found.
        """
        hits = self.search_similar(query_text, top_k=1, min_similarity=threshold)
        if hits and hits[0].churn_prevented:
            best = hits[0]
            return {
                "matched_memory_id": best.memory_id,
                "similarity_score": best.similarity_score,
                "strategy": best.resolution_strategy,
                "suggested_cost_usd": best.cost_usd,
                "confidence": "HIGH"
            }
        return None

    def get_memory_stats(self) -> Dict[str, Any]:
        return {
            "working_memory_active_keys": self.working_memory.size(),
            "episodic_memory_items_total": len(self._episodic_store),
            "vector_embedding_dimension": 64
        }

# Global singleton
_episodic_memory = None

def get_episodic_memory() -> VectorEpisodicMemory:
    global _episodic_memory
    if _episodic_memory is None:
        _episodic_memory = VectorEpisodicMemory()
    return _episodic_memory
