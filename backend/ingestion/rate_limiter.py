import time
from typing import Dict, Tuple, Any
from enum import Enum

class TenantTier(str, Enum):
    STARTER = "starter"
    PRO = "pro"
    ENTERPRISE = "enterprise"

TIER_LIMITS = {
    "starter": 100,      # 100 req/min
    "pro": 500,          # 500 req/min
    "enterprise": 10000  # 10,000 req/min
}

class TokenBucketRateLimiter:
    """
    Token Bucket Rate Limiter supporting per-tenant subscription quotas.
    Enforces throughput boundaries to prevent noisy neighbor contention.
    """
    def __init__(self):
        # tenant_id -> {"tokens": float, "last_updated": float, "tier": str}
        self.buckets: Dict[str, Dict[str, Any]] = {}

    def check_rate_limit(self, tenant_id: str, tier: str = "pro") -> Tuple[bool, int, float]:
        """
        Evaluates whether a tenant request is permitted under their tier rate limit.
        Returns:
          (is_allowed: bool, remaining_tokens: int, retry_after_seconds: float)
        """
        now = time.time()
        capacity = TIER_LIMITS.get(tier.lower(), TIER_LIMITS["pro"])
        refill_rate = capacity / 60.0  # tokens added per second

        if tenant_id not in self.buckets:
            self.buckets[tenant_id] = {
                "tokens": capacity - 1,
                "last_updated": now,
                "tier": tier
            }
            return True, int(capacity - 1), 0.0

        b = self.buckets[tenant_id]
        elapsed = now - b["last_updated"]
        # Refill tokens up to maximum capacity
        b["tokens"] = min(capacity, b["tokens"] + elapsed * refill_rate)
        b["last_updated"] = now

        if b["tokens"] >= 1.0:
            b["tokens"] -= 1.0
            return True, int(b["tokens"]), 0.0
        else:
            # Rate limit exceeded
            tokens_needed = 1.0 - b["tokens"]
            retry_after = round(tokens_needed / refill_rate, 2)
            return False, 0, max(0.1, retry_after)

# Global rate limiter instance
_global_rate_limiter = TokenBucketRateLimiter()

def get_rate_limiter() -> TokenBucketRateLimiter:
    return _global_rate_limiter

TenantRateLimiter = TokenBucketRateLimiter
