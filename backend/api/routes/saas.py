from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.saas.control_plane import get_saas_control_plane, PLAN_CATALOG

router = APIRouter(prefix="/saas", tags=["SaaS Multi-Tenant Control Plane"])


class LoginRequest(BaseModel):
    email: str = "director@brandsynapse.ai"
    tenant_id: str = "tenant_enterprise_01"


class CreateWorkspaceRequest(BaseModel):
    name: str
    owner_email: str = "admin@company.io"
    tier: str = "pro"


class UpgradeTierRequest(BaseModel):
    tier: str


class CreateAPIKeyRequest(BaseModel):
    label: str = "Production Client Key"
    scopes: Optional[List[str]] = Field(default_factory=lambda: ["ingest:write", "swarm:execute", "analytics:read"])


@router.get("/plans")
async def list_plans() -> Dict[str, Any]:
    return PLAN_CATALOG


@router.get("/workspaces")
async def list_workspaces() -> List[Dict[str, Any]]:
    cp = get_saas_control_plane()
    return [w.model_dump() for w in cp.list_workspaces()]


@router.post("/workspaces")
async def create_workspace(req: CreateWorkspaceRequest) -> Dict[str, Any]:
    cp = get_saas_control_plane()
    ws = cp.create_workspace(name=req.name, owner_email=req.owner_email, tier=req.tier)
    return ws.model_dump()


@router.post("/auth/login")
async def login(req: LoginRequest) -> Dict[str, Any]:
    cp = get_saas_control_plane()
    return cp.login_session(email=req.email, tenant_id=req.tenant_id)


@router.get("/workspaces/{tenant_id}/usage")
async def get_usage(tenant_id: str) -> Dict[str, Any]:
    cp = get_saas_control_plane()
    return cp.get_usage(tenant_id)


@router.post("/workspaces/{tenant_id}/meter")
async def meter_event(tenant_id: str, count: int = 1) -> Dict[str, Any]:
    cp = get_saas_control_plane()
    return cp.record_event_usage(tenant_id, count=count)


@router.post("/workspaces/{tenant_id}/upgrade")
async def upgrade_tier(tenant_id: str, req: UpgradeTierRequest) -> Dict[str, Any]:
    cp = get_saas_control_plane()
    try:
        return cp.upgrade_tier(tenant_id, req.tier)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/workspaces/{tenant_id}/keys")
async def list_keys(tenant_id: str) -> List[Dict[str, Any]]:
    cp = get_saas_control_plane()
    return [k.model_dump() for k in cp.list_api_keys(tenant_id)]


@router.post("/workspaces/{tenant_id}/keys")
async def create_key(tenant_id: str, req: CreateAPIKeyRequest) -> Dict[str, Any]:
    cp = get_saas_control_plane()
    return cp.create_api_key(tenant_id, label=req.label, scopes=req.scopes)


@router.delete("/workspaces/{tenant_id}/keys/{key_id}")
async def revoke_key(tenant_id: str, key_id: str) -> Dict[str, Any]:
    cp = get_saas_control_plane()
    ok = cp.revoke_api_key(tenant_id, key_id)
    if not ok:
        raise HTTPException(status_code=404, detail="API key not found")
    return {"status": "revoked", "key_id": key_id}
