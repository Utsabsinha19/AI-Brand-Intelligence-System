import logging
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException

from backend.api.schemas import (
    SpatialTelemetryRequest,
    SpatialTelemetryResponse,
    BiometricProcessRequest,
    BiometricProcessResponse,
    PQCTokenizeRequest,
    PQCTokenizeResponse,
    PQCEncryptRequest,
    PQCEncryptResponse,
    DisparateImpactRequest,
    DisparateImpactResponse,
    ComplianceStatusResponse,
    GraphRAGCausalQueryRequest,
    GraphRAGCausalQueryResponse,
    V9EventOrchestrateRequest,
    V9EventOrchestrateResponse
)

from backend.spatial.telemetry_engine import (
    get_spatial_telemetry_engine,
    SpatialTelemetryPayload,
    SpatialDeviceContext,
    GazeTelemetry,
    SpatialAudioTelemetry,
    ObjectInteraction
)
from backend.biometrics.sensor_fusion import (
    get_biometric_fusion_engine,
    BiometricStreamPayload,
    GSRReading,
    HRVReading,
    ThermalReading
)
from backend.security.pqc import get_pqc_tokenizer, get_pqc_vault
from backend.governance.eu_ai_act import get_governance_engine
from backend.graph.causal_reasoner import get_graph_causal_reasoner
from backend.core.v9_orchestrator import (
    get_v9_cognitive_engine,
    AdvancedEventPayload,
    BiometricReading,
    SpatialTelemetry
)

logger = logging.getLogger("api.routes.v9_frontier")

router = APIRouter(tags=["v9 Frontier Intelligence"])


@router.post("/spatial/telemetry", response_model=SpatialTelemetryResponse)
async def ingest_spatial_telemetry(req: SpatialTelemetryRequest):
    """
    Ingests OpenXR / Vision Pro / Meta Quest 3 spatial computing telemetry.
    Computes Gaze Sentiment Index (GSI), Rejection Velocity (IRV), and 3D point-cloud indexing.
    """
    engine = get_spatial_telemetry_engine()
    payload = SpatialTelemetryPayload(
        session_id=req.session_id,
        tenant_id=req.tenant_id,
        user_id=req.user_id,
        device_context=SpatialDeviceContext(platform=req.platform),
        gaze=GazeTelemetry(
            fixation_duration_sec=req.dwell_time_focused_sec,
            total_scene_time_sec=req.total_scene_time_sec,
            pupil_dilation_delta_mm=req.pupil_dilation_delta_mm
        ),
        audio=SpatialAudioTelemetry(
            audio_valence=req.audio_valence
        ),
        interaction=ObjectInteraction(
            dwell_time_sec=req.dwell_time_focused_sec,
            rejection_velocity_m_s=req.rejection_velocity_m_s,
            spatial_coords=req.coordinates
        )
    )
    res = engine.process_telemetry(payload)
    return SpatialTelemetryResponse(
        session_id=res.session_id,
        tenant_id=res.tenant_id,
        gaze_sentiment_index=res.gaze_sentiment_index,
        interaction_rejection_velocity=res.interaction_rejection_velocity,
        dwell_to_dislike_ratio=res.dwell_to_dislike_ratio,
        aversion_detected=res.aversion_detected,
        attention_engagement_level=res.attention_engagement_level,
        spatial_cluster_id=res.spatial_cluster_id,
        heatmap_point=res.heatmap_point,
        processing_latency_ms=res.processing_latency_ms
    )


@router.get("/spatial/heatmap", response_model=List[Dict[str, Any]])
async def get_spatial_heatmap(tenant_id: Optional[str] = None, limit: int = 100):
    """
    Returns 3D point-cloud heatmaps aggregated from spatial gaze and interaction coordinates.
    """
    engine = get_spatial_telemetry_engine()
    return engine.get_heatmap_point_cloud(tenant_id=tenant_id, limit=limit)


@router.post("/biometrics/process", response_model=BiometricProcessResponse)
async def process_biometric_stream(req: BiometricProcessRequest):
    """
    Processes opt-in Galvanic Skin Response (GSR), Heart Rate Variability (HRV),
    and Facial Thermal micro-expressions to calculate stress scores and frustration escalation.
    """
    engine = get_biometric_fusion_engine()
    payload = BiometricStreamPayload(
        tenant_id=req.tenant_id,
        session_id=req.session_id,
        participant_id=req.participant_id,
        opt_in_consent=req.opt_in_consent,
        gsr=GSRReading(microsiemens=req.gsr_microsiemens, recent_delta_300ms=req.gsr_delta_300ms),
        hrv=HRVReading(rmssd_ms=req.hrv_rmssd_ms),
        thermal=ThermalReading(facial_temp_c=req.thermal_facial_temp_c, periorbital_delta_c=req.periorbital_delta_c)
    )
    res = engine.process_biometrics(payload)
    return BiometricProcessResponse(
        session_id=res.session_id,
        tenant_id=res.tenant_id,
        participant_id=res.participant_id,
        consent_valid=res.consent_valid,
        filtered_gsr=res.filtered_gsr,
        filtered_hrv_rmssd=res.filtered_hrv_rmssd,
        biometric_stress_score=res.biometric_stress_score,
        physiological_arousal=res.physiological_arousal,
        physiological_valence=res.physiological_valence,
        arousal_spike_detected=res.arousal_spike_detected,
        frustration_escalation=res.frustration_escalation,
        quadrant=res.quadrant,
        processing_latency_ms=res.processing_latency_ms
    )


@router.post("/security/pqc/tokenize", response_model=PQCTokenizeResponse)
async def tokenize_pqc_pii(req: PQCTokenizeRequest):
    """
    Performs tenant-salted HMAC-SHA3-512 quantum-safe tokenization of sensitive PII.
    """
    tokenizer = get_pqc_tokenizer()
    token = tokenizer.tokenize(req.raw_pii, req.tenant_id)
    return PQCTokenizeResponse(
        tenant_id=req.tenant_id,
        token=token,
        algorithm="HMAC-SHA3-512 (Post-Quantum Safe)"
    )


@router.post("/security/pqc/encrypt", response_model=PQCEncryptResponse)
async def encrypt_pqc_data(req: PQCEncryptRequest):
    """
    Encrypts sensitive data payloads with AES-256-GCM using keys encapsulated via CRYSTALS-Kyber-1024.
    """
    vault = get_pqc_vault()
    if req.force_key_rotation:
        vault.get_or_rotate_key(req.tenant_id, force_rotation=True)
    res = vault.encrypt_payload(req.plaintext_payload, req.tenant_id)
    return PQCEncryptResponse(
        status=res["status"],
        algorithm=res["algorithm"],
        key_id=res["key_id"],
        ciphertext_b64=res["ciphertext_b64"],
        nonce_b64=res["nonce_b64"],
        auth_tag_b64=res["auth_tag_b64"],
        kyber_encapsulation_token=res["kyber_encapsulation_token"],
        timestamp=res["timestamp"]
    )


@router.get("/governance/compliance-status", response_model=ComplianceStatusResponse)
async def get_governance_compliance_status():
    """
    Autonomous EU AI Act and ISO/IEC 42001 compliance audit status and cryptographic ledger verification.
    """
    gov = get_governance_engine()
    status = gov.get_compliance_status()
    return ComplianceStatusResponse(
        governance_version=status.governance_version,
        eu_ai_act_compliance_status=status.eu_ai_act_compliance_status,
        monitored_models_count=status.monitored_models_count,
        total_audit_blocks=status.total_audit_blocks,
        ledger_integrity_verified=status.ledger_integrity_verified,
        active_risk_tiers=status.active_risk_tiers,
        last_audit_timestamp=status.last_audit_timestamp
    )


@router.get("/governance/lineage/{model_id}")
async def get_model_lineage(model_id: str):
    """
    Returns automated ISO/IEC 42001 Model Card and data provenance record.
    """
    gov = get_governance_engine()
    card = gov.get_model_card(model_id)
    if not card:
        raise HTTPException(status_code=404, detail=f"Model card for '{model_id}' not found.")
    return card


@router.post("/governance/audit/disparate-impact", response_model=DisparateImpactResponse)
async def audit_disparate_impact(req: DisparateImpactRequest):
    """
    Audits disparate impact across demographic groups and enforces the 80% (Four-Fifths) rule.
    """
    gov = get_governance_engine()
    res = gov.calculate_disparate_impact(
        unprotected_total=req.unprotected_total,
        unprotected_negatives=req.unprotected_negatives,
        protected_total=req.protected_total,
        protected_negatives=req.protected_negatives,
        unprotected_name=req.unprotected_name,
        protected_name=req.protected_name
    )
    return DisparateImpactResponse(
        unprotected_group=res.unprotected_group.model_dump(),
        protected_group=res.protected_group.model_dump(),
        disparate_impact_ratio=res.disparate_impact_ratio,
        four_fifths_rule_passed=res.four_fifths_rule_passed,
        alert_triggered=res.alert_triggered,
        remediation_recommendation=res.remediation_recommendation
    )


@router.get("/governance/audit/ledger")
async def get_governance_audit_ledger(limit: int = 50):
    """
    Returns the immutable cryptographically chained SHA3-512 audit blocks.
    """
    gov = get_governance_engine()
    blocks = gov.get_audit_ledger(limit=limit)
    return [b.model_dump() for b in blocks]


@router.post("/graph/causal-reasoning", response_model=GraphRAGCausalQueryResponse)
async def execute_graphrag_causal_reasoning(req: GraphRAGCausalQueryRequest):
    """
    Executes Cypher multi-hop graph traversals combined with semantic reasoning
    to pinpoint supply-chain causes behind customer sentiment declines.
    """
    graph_engine = get_graph_causal_reasoner()
    res = graph_engine.execute_cypher_causal_query(
        tenant_id=req.tenant_id,
        sentiment_threshold=req.sentiment_threshold,
        query_text=req.query_text
    )
    return GraphRAGCausalQueryResponse(
        tenant_id=res.tenant_id,
        query_text=res.query_text,
        cypher_query_executed=res.cypher_query_executed,
        causal_findings=[f.model_dump() for f in res.causal_findings],
        nodes=res.nodes,
        edges=res.edges,
        traversal_hops=res.traversal_hops,
        execution_time_ms=res.execution_time_ms
    )


@router.post("/v9/orchestrate", response_model=V9EventOrchestrateResponse)
async def orchestrate_v9_event(req: V9EventOrchestrateRequest):
    """
    Unified v9.0 Cognitive Engine: Ingests spatial, biometric, text, PQC hashes,
    and checks EU AI Act compliance in a single pipeline.
    """
    engine = get_v9_cognitive_engine()
    
    bio_reading = None
    if req.gsr_microsiemens is not None and req.hrv_rmssd_ms is not None:
        bio_reading = BiometricReading(
            gsr_microsiemens=req.gsr_microsiemens,
            hrv_rmssd_ms=req.hrv_rmssd_ms,
            thermal_facial_temp_c=req.thermal_facial_temp_c or 36.6
        )

    spat_reading = None
    if req.gaze_dwell_time_sec is not None:
        spat_reading = SpatialTelemetry(
            gaze_dwell_time_sec=req.gaze_dwell_time_sec,
            pupil_dilation_mm=req.pupil_dilation_mm or 0.5,
            rejection_velocity_m_s=req.rejection_velocity_m_s or 0.2
        )

    payload = AdvancedEventPayload(
        event_id=req.event_id,
        tenant_id=req.tenant_id,
        text_content=req.text_content,
        biometrics=bio_reading,
        spatial=spat_reading
    )

    res = await engine.process_event(payload)
    return V9EventOrchestrateResponse(
        status=res["status"],
        pqc_token=res["pqc_token"],
        biometric_stress_score=res["biometric_stress_score"],
        spatial_engagement_index=res["spatial_engagement_index"],
        eu_ai_act_compliance=res["eu_ai_act_compliance"],
        causal_graph_insights=res.get("causal_graph_insights", []),
        processing_latency_ms=res["processing_latency_ms"]
    )
