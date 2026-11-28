import logging
from typing import Dict, Any, List
from fastapi import APIRouter, HTTPException, Depends

from backend.api.schemas import (
    AgentState,
    ToolCallRequest,
    ToolCallResponse,
    HITLApprovalItem,
    HITLDecisionRequest,
    HITLDecisionResult,
    MemoryQueryRequest,
    MemoryQueryResultItem,
    SwarmStatusResponse
)
from backend.agents.orchestrator import get_swarm_orchestrator
from backend.agents.tools import get_tool_registry
from backend.agents.memory import get_episodic_memory
from backend.agents.hitl import get_hitl_gateway

logger = logging.getLogger("api.routes.v7_agents")

router = APIRouter(tags=["v7 Multi-Agent Swarm"])

@router.post("/agents/swarm/execute", response_model=AgentState)
async def execute_swarm_pipeline(payload: Dict[str, Any]):
    """
    Dispatches an incoming feedback event into the Autonomous Multi-Agent Swarm (v7.0).
    Orchestrates execution across Agent-Ingest, Agent-NLP, Agent-Finance, Agent-CX, Agent-Radar, and Agent-Crisis.
    """
    if "raw_text" not in payload or not payload["raw_text"]:
        raise HTTPException(status_code=400, detail="Field 'raw_text' is required.")

    swarm = get_swarm_orchestrator()
    try:
        result_state = await swarm.run_pipeline(payload)
        return result_state
    except Exception as e:
        logger.error(f"Swarm orchestration error: {e}")
        raise HTTPException(status_code=500, detail=f"Swarm execution failed: {str(e)}")

@router.post("/agents/tools/call", response_model=ToolCallResponse)
async def call_swarm_tool(req: ToolCallRequest):
    """
    Invokes a specialized tool from the Swarm Tool Registry with parameter validation.
    """
    registry = get_tool_registry()
    try:
        res = registry.execute(req.tool_name, req.parameters)
        return ToolCallResponse(
            tool_name=req.tool_name,
            status=res["status"],
            output=res.get("output", {}),
            execution_time_ms=res.get("execution_time_ms", 0.0)
        )
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/agents/tools/list", response_model=List[Dict[str, Any]])
async def list_swarm_tools():
    """
    Returns the formal JSON schema contracts for all 18 registered swarm tools.
    """
    registry = get_tool_registry()
    return registry.list_tools()

@router.get("/agents/hitl/pending", response_model=List[HITLApprovalItem])
async def get_pending_hitl_approvals():
    """
    Retrieves all high-dollar or critical actions awaiting human-in-the-loop authorization.
    """
    gateway = get_hitl_gateway()
    return gateway.get_pending_approvals()

@router.post("/agents/hitl/decision", response_model=HITLDecisionResult)
async def submit_hitl_decision(req: HITLDecisionRequest):
    """
    Submits a human approval/rejection/escalation decision for an action card.
    If approved, dispatches the remediation API execution immediately.
    """
    gateway = get_hitl_gateway()
    try:
        decision_res = gateway.process_decision(req)
        return decision_res
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/agents/memory/query", response_model=List[MemoryQueryResultItem])
async def query_episodic_memory(req: MemoryQueryRequest):
    """
    Executes vector cosine similarity search over historical customer resolution episodes.
    """
    memory = get_episodic_memory()
    try:
        results = memory.search_similar(
            query_text=req.query_text,
            complaint_type=req.complaint_type,
            top_k=req.top_k,
            min_similarity=req.min_similarity
        )
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/agents/swarm/status", response_model=SwarmStatusResponse)
async def get_swarm_status():
    """
    Returns the operational state, active agent roster, memory counts, and pending HITL approvals.
    """
    swarm = get_swarm_orchestrator()
    status = swarm.get_swarm_status()
    return SwarmStatusResponse(
        orchestrator_version=status["orchestrator_version"],
        active_agents=status["active_agents"],
        memory_stats=status["memory_stats"],
        hitl_pending_count=status["hitl_pending_count"],
        total_events_processed=status["total_events_processed"]
    )
