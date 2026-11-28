import hashlib
import hmac
import secrets
import time
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field

from config.settings import settings
from backend.ingestion.rate_limiter import TenantTier, TIER_LIMITS


PLAN_CATALOG: Dict[str, Dict[str, Any]] = {
    "starter": {
        "name": "Starter",
        "price_monthly_usd": 0,
        "monthly_event_quota": 10000,
        "rpm_limit": TIER_LIMITS["starter"],
        "max_seats": 3,
        "features": ["3D Swarm Core", "Hybrid Sentiment + PII Masking", "10k Events / mo"],
    },
    "pro": {
        "name": "Growth Pro",
        "price_monthly_usd": 299,
        "monthly_event_quota": 250000,
        "rpm_limit": TIER_LIMITS["pro"],
        "max_seats": 15,
        "features": ["All 4 3D WebGL Modes", "HITL Slack Gateway", "Causal DAG & RaR", "250k Events / mo"],
    },
    "enterprise": {
        "name": "Enterprise Flagship",
        "price_monthly_usd": 1499,
        "monthly_event_quota": 5000000,
        "rpm_limit": TIER_LIMITS["enterprise"],
        "max_seats": 100,
        "features": ["Neuromorphic SNN (<1ms)", "Kyber-1024 PQC & zk-SNARKs", "100k Synthetic Swarm", "5M Events / mo"],
    },
}


class WorkspaceRecord(BaseModel):
    tenant_id: str
    name: str
    tier: str = "enterprise"
    role: str = "Admin"
    owner_email: str = "director@brandsynapse.ai"
    events_used_month: int = 0
    active_seats: int = 1
    created_at: float = Field(default_factory=time.time)


class APIKeyRecord(BaseModel):
    key_id: str
    tenant_id: str
    label: str
    prefix: str
    scopes: List[str]
    created_at: float = Field(default_factory=time.time)
    revoked: bool = False


class SaaSControlPlane:
    """
    Multi-Tenant SaaS Control Plane:
    Manages workspaces, plan tiers, usage metering, scoped API keys, and HMAC session tokens.
    """

    def __init__(self):
        self.workspaces: Dict[str, WorkspaceRecord] = {}
        self.api_keys: Dict[str, List[APIKeyRecord]] = {}
        self._seed_demo_workspaces()

    def _seed_demo_workspaces(self):
        seeds = [
            WorkspaceRecord(
                tenant_id="tenant_enterprise_01",
                name="Acme Global Retail",
                tier="enterprise",
                role="Admin",
                owner_email="vp.cx@acmeglobal.io",
                events_used_month=1482400,
                active_seats=24,
            ),
            WorkspaceRecord(
                tenant_id="tenant_growth_02",
                name="NovaFinTech Cloud",
                tier="pro",
                role="Analyst",
                owner_email="ops@novafintech.co",
                events_used_month=84210,
                active_seats=8,
            ),
            WorkspaceRecord(
                tenant_id="tenant_starter_03",
                name="IndieLab Studio",
                tier="starter",
                role="Admin",
                owner_email="founder@indielab.dev",
                events_used_month=2340,
                active_seats=2,
            ),
        ]
        for ws in seeds:
            self.workspaces[ws.tenant_id] = ws
            self.api_keys[ws.tenant_id] = [
                APIKeyRecord(
                    key_id=f"key_{ws.tenant_id[-2:]}_01",
                    tenant_id=ws.tenant_id,
                    label="Production Ingestion Key",
                    prefix=f"bs_live_{ws.tenant_id[-2:]}a9...f41c",
                    scopes=["ingest:write", "swarm:execute", "analytics:read"],
                )
            ]

    def list_workspaces(self) -> List[WorkspaceRecord]:
        return list(self.workspaces.values())

    def create_workspace(self, name: str, owner_email: str, tier: str = "pro") -> WorkspaceRecord:
        clean_tier = tier.lower() if tier.lower() in PLAN_CATALOG else "pro"
        tenant_id = f"tenant_{secrets.token_hex(4)}"
        ws = WorkspaceRecord(
            tenant_id=tenant_id,
            name=name.strip() or "New Workspace",
            tier=clean_tier,
            role="Admin",
            owner_email=owner_email,
            events_used_month=0,
            active_seats=1,
        )
        self.workspaces[tenant_id] = ws
        self.api_keys[tenant_id] = []
        return ws

    def login_session(self, email: str, tenant_id: str) -> Dict[str, Any]:
        ws = self.workspaces.get(tenant_id) or next(iter(self.workspaces.values()))
        payload = f"{email}:{ws.tenant_id}:{ws.tier}:{int(time.time())}"
        sig = hmac.new(settings.SECRET_KEY.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()[:32]
        return {
            "access_token": f"bs_sess_{sig}",
            "token_type": "bearer",
            "user_email": email,
            "role": ws.role,
            "workspace": ws.model_dump(),
            "plan": PLAN_CATALOG[ws.tier],
        }

    def get_usage(self, tenant_id: str) -> Dict[str, Any]:
        ws = self.workspaces.get(tenant_id) or next(iter(self.workspaces.values()))
        plan = PLAN_CATALOG.get(ws.tier, PLAN_CATALOG["pro"])
        quota = plan["monthly_event_quota"]
        pct = round(min(100.0, (ws.events_used_month / max(quota, 1)) * 100.0), 2)
        return {
            "tenant_id": ws.tenant_id,
            "workspace_name": ws.name,
            "tier": ws.tier,
            "plan_name": plan["name"],
            "price_monthly_usd": plan["price_monthly_usd"],
            "events_used_month": ws.events_used_month,
            "monthly_event_quota": quota,
            "quota_utilization_pct": pct,
            "rpm_limit": plan["rpm_limit"],
            "active_seats": ws.active_seats,
            "max_seats": plan["max_seats"],
            "features": plan["features"],
        }

    def record_event_usage(self, tenant_id: str, count: int = 1) -> Dict[str, Any]:
        ws = self.workspaces.get(tenant_id)
        if ws:
            ws.events_used_month += max(1, count)
        return self.get_usage(tenant_id)

    def upgrade_tier(self, tenant_id: str, new_tier: str) -> Dict[str, Any]:
        tier_key = new_tier.lower()
        if tier_key not in PLAN_CATALOG:
            raise ValueError(f"Unsupported tier '{new_tier}'. Choose from {list(PLAN_CATALOG.keys())}.")
        ws = self.workspaces.get(tenant_id)
        if not ws:
            raise KeyError(f"Workspace '{tenant_id}' not found.")
        ws.tier = TenantTier(tier_key).value
        return self.get_usage(tenant_id)

    def list_api_keys(self, tenant_id: str) -> List[APIKeyRecord]:
        return [k for k in self.api_keys.get(tenant_id, []) if not k.revoked]

    def create_api_key(self, tenant_id: str, label: str, scopes: Optional[List[str]] = None) -> Dict[str, Any]:
        raw_secret = f"bs_live_{secrets.token_hex(16)}"
        rec = APIKeyRecord(
            key_id=f"key_{secrets.token_hex(4)}",
            tenant_id=tenant_id,
            label=label.strip() or "API Key",
            prefix=f"{raw_secret[:12]}...{raw_secret[-4:]}",
            scopes=scopes or ["ingest:write", "swarm:execute", "analytics:read"],
        )
        self.api_keys.setdefault(tenant_id, []).append(rec)
        return {
            "key": rec.model_dump(),
            "plaintext_secret": raw_secret,
        }

    def revoke_api_key(self, tenant_id: str, key_id: str) -> bool:
        for k in self.api_keys.get(tenant_id, []):
            if k.key_id == key_id:
                k.revoked = True
                return True
        return False


_saas_instance: Optional[SaaSControlPlane] = None


def get_saas_control_plane() -> SaaSControlPlane:
    global _saas_instance
    if _saas_instance is None:
        _saas_instance = SaaSControlPlane()
    return _saas_instance
