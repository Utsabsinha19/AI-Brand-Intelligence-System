from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime
import uuid

class RawFeedbackPayload(BaseModel):
    """
    Canonical Ingestion Contract representing incoming customer feedback
    across any channel (Webhooks, Twitter SSE, Reddit, Scrapers).
    """
    event_id: str = Field(default_factory=lambda: f"evt_{uuid.uuid4().hex[:12]}")
    tenant_id: str = Field(default="default_tenant")
    source: str = Field(default="generic_webhook")
    source_item_id: Optional[str] = None
    raw_text: str
    author_id: Optional[str] = "anonymous"
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)

class SentimentScore(BaseModel):
    """
    Granular sentiment classification with polarity score and confidence.
    """
    label: str  # Positive, Negative, Neutral
    score: float
    confidence: float
    probabilities: Dict[str, float] = Field(default_factory=dict)

class ComplaintAnalysis(BaseModel):
    """
    Operational complaint taxonomy and churn threat level.
    """
    is_complaint: bool
    confidence: float
    categories: List[str] = Field(default_factory=list)
    urgency_level: str  # Low, Medium, High, Critical

class AspectSentiment(BaseModel):
    """
    Per-aspect attribution (e.g. Delivery, Quality, Support).
    """
    aspect: str
    sentiment: str
    score: float
    mentioned: bool = True

class EnrichedFeedbackPayload(BaseModel):
    """
    Canonical Enriched Output Contract representing fully processed feedback
    ready for ClickHouse storage and real-time WebSocket broadcast.
    """
    event_id: str
    tenant_id: str
    source: str
    raw_text: str
    cleaned_text: str
    language: str = "en"
    timestamp: datetime
    processed_at: datetime = Field(default_factory=datetime.utcnow)
    processing_latency_ms: float
    sentiment: SentimentScore
    complaint: ComplaintAnalysis
    aspects: List[AspectSentiment] = Field(default_factory=list)
    keywords: List[str] = Field(default_factory=list)
    topic_id: int = 0
    topic_label: str = "General Feedback"
    pii_redacted_count: int = 0

class WebSocketMessage(BaseModel):
    """
    Real-time push payload schema sent to WebSocket subscribers.
    """
    type: str  # "METRIC_UPDATE" | "FEED_EVENT" | "ALERT" | "PONG"
    tenant_id: str = "default_tenant"
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    data: Dict[str, Any] = Field(default_factory=dict)

# =============================================================================
# VERSION 6.0: NEXT-GENERATION DISRUPTIVE INNOVATION DATA CONTRACTS
# =============================================================================

# --- Feature 1: Brand Digital Twin & "What-If" Simulation ---
class SimulationRequest(BaseModel):
    tenant_id: str = "default_tenant"
    scenario_prompt: str
    cohort_sample_size: int = 10000
    parameters: Dict[str, Any] = Field(default_factory=dict)

class ProjectedSimulationMetrics(BaseModel):
    sentiment_shift: float
    projected_churn_rate_delta: str
    predicted_top_complaint: str
    risk_level: str

class SyntheticFeedbackSample(BaseModel):
    cohort: str
    simulated_reaction: str
    sentiment_score: float

class SimulationResult(BaseModel):
    simulation_id: str = Field(default_factory=lambda: f"sim_{uuid.uuid4().hex[:12]}")
    tenant_id: str
    scenario_prompt: str
    projected_metrics: ProjectedSimulationMetrics
    synthetic_feedback_samples: List[SyntheticFeedbackSample] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=datetime.utcnow)

# --- Feature 2: Autonomous "Self-Healing CX" Resolution Agents ---
class AutonomousRemediationAction(BaseModel):
    action_id: str = Field(default_factory=lambda: f"act_{uuid.uuid4().hex[:10]}")
    event_id: str
    tenant_id: str
    author_id: str
    complaint_category: str
    credit_value_usd: float
    tier: str  # ZERO_TOUCH_AUTONOMOUS | ONE_CLICK_APPROVAL_REQUIRED | ESCALATE_TO_HUMAN_EXECUTIVE
    connector: str  # shopify | zendesk | stripe
    action_type: str  # refund | credit | replacement | priority_ticket
    description: str
    status: str = "AWAITING_APPROVAL"  # EXECUTED | AWAITING_APPROVAL | ESCALATED
    tracking_reference: str = Field(default_factory=lambda: f"BS-AUTOREMEDY-{uuid.uuid4().hex[:8].upper()}")
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class RemediationExecutionResult(BaseModel):
    success: bool
    action_id: str
    status: str
    message: str
    tracking_reference: str
    executed_at: datetime = Field(default_factory=datetime.utcnow)

# --- Feature 3: Revenue-At-Risk Financial Attribution Engine ---
class RevenueAtRiskItem(BaseModel):
    complaint_category: str
    impacted_accounts: int
    total_arr_exposed: float
    avg_churn_probability: float
    net_revenue_at_risk: float

class RevenueAtRiskBreakdown(BaseModel):
    tenant_id: str
    total_arr_at_risk: float
    impacted_accounts_total: int
    categories: List[RevenueAtRiskItem] = Field(default_factory=list)
    clickhouse_query: str
    as_of: datetime = Field(default_factory=datetime.utcnow)

# --- Feature 4: Multimodal Emotion & Vision Intelligence ---
class AcousticProsodyAnalysis(BaseModel):
    pitch_variance_hz: float
    volume_rms_db: float
    speech_rate_wpm: float
    vocal_distress_score: float  # 0.0 to 1.0

class VisionDefectAnalysis(BaseModel):
    detected_defect: Optional[str] = None
    defect_confidence: float = 0.0
    ocr_extracted_text: Optional[str] = None
    ocr_error_code: Optional[str] = None

class MultimodalFeedbackPayload(BaseModel):
    event_id: str = Field(default_factory=lambda: f"mm_{uuid.uuid4().hex[:10]}")
    tenant_id: str = "default_tenant"
    media_type: str  # voice_audio | product_image | chat_screenshot
    raw_text: Optional[str] = None
    media_metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class MultimodalAnalysisResult(BaseModel):
    event_id: str
    media_type: str
    transcript: str
    prosody: Optional[AcousticProsodyAnalysis] = None
    vision: Optional[VisionDefectAnalysis] = None
    fused_sentiment: SentimentScore
    fused_urgency: str
    inferred_intent: str

# --- Feature 5: Competitive Vulnerability Radar & Counter-Strikes ---
class CompetitiveVulnerabilityAlert(BaseModel):
    alert_id: str = Field(default_factory=lambda: f"cva_{uuid.uuid4().hex[:10]}")
    competitor_name: str
    sentiment_brand: float
    sentiment_competitor: float
    sentiment_gap: float
    competitor_drop_1h_pct: float
    vulnerability_detected: bool
    reason: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class CounterStrikePlaybook(BaseModel):
    playbook_id: str = Field(default_factory=lambda: f"pb_{uuid.uuid4().hex[:8]}")
    competitor_name: str
    conquest_campaign_name: str
    target_keywords: List[str]
    offer_messaging: str
    budget_allocated_usd: float
    status: str = "ACTIVATED"
    slack_battlecard_dispatched: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)

# --- Feature 6: Causal Root-Cause Graph (DAG) & PR Crisis Simulator ---
class CausalNode(BaseModel):
    node_id: str
    label: str
    node_type: str  # root_cause | mechanism | intermediate_effect | public_surge
    severity: str

class CausalEdge(BaseModel):
    source_id: str
    target_id: str
    causal_relation: str
    weight: float

class CausalGraphDAG(BaseModel):
    nodes: List[CausalNode]
    edges: List[CausalEdge]
    critical_path: List[str]

class PRCrisisBrief(BaseModel):
    brief_id: str = Field(default_factory=lambda: f"pr_{uuid.uuid4().hex[:10]}")
    spike_rate_events_per_min: float
    root_cause_summary: str
    event_timeline: List[str]
    viral_customer_quotes: List[str]
    press_release_draft: str
    customer_response_template: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

# --- Feature 7: Geo-Spatial Heatmapping & Environmental Correlation ---
class GeoSpatialCluster(BaseModel):
    cluster_id: str
    region: str
    city: str
    latitude: float
    longitude: float
    h3_index: str
    event_count: int
    negative_ratio: float
    primary_complaint: str

class EnvironmentalCorrelation(BaseModel):
    correlation_id: str = Field(default_factory=lambda: f"ec_{uuid.uuid4().hex[:8]}")
    region: str
    external_factor: str  # blizzard_warning | isp_outage | logistics_hub_closure
    external_severity: str
    pearson_correlation: float
    external_causality_confirmed: bool
    insight_statement: str

# --- Version 7.0: Autonomous Multi-Agent Orchestration Framework ---

class AgentState(BaseModel):
    event_id: str
    tenant_id: str
    customer_id: str = "cust_anonymous"
    order_id: str = "ord_unspecified"
    raw_text: str
    cleaned_text: str = ""
    pii_redacted: bool = False
    sentiment_label: str = "Neutral"
    sentiment_score: float = 0.0
    sentiment_confidence: float = 0.0
    urgency_level: str = "Low"
    absa_tags: List[str] = Field(default_factory=list)
    topic_velocity: float = 0.0
    customer_ltv_usd: float = 0.0
    revenue_at_risk_usd: float = 0.0
    churn_probability: float = 0.0
    recommended_action: str = ""
    remediation_amount_usd: float = 0.0
    action_type: str = "apology_email"  # issue_credit | replacement_order | apology_email | escalate_to_human
    action_status: str = "PENDING"      # AUTO_EXECUTED | HITL_PENDING | HITL_APPROVED | HITL_REJECTED | ESCALATED
    hitl_required: bool = False
    agent_logs: List[Dict[str, Any]] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class CXRemediationToolParameters(BaseModel):
    tenant_id: str
    customer_id: str
    order_id: str
    complaint_type: str  # logistics_delay | damaged_goods | billing_error | product_defect
    urgency_level: str   # Low | Medium | High | Critical
    action_type: str     # issue_credit | replacement_order | apology_email | escalate_to_human
    amount_usd: float

class HITLApprovalItem(BaseModel):
    approval_id: str = Field(default_factory=lambda: f"hitl_{uuid.uuid4().hex[:8]}")
    event_id: str
    tenant_id: str
    customer_id: str
    order_id: str
    complaint_type: str
    action_type: str
    amount_usd: float
    urgency_level: str
    confidence: float = 0.85
    status: str = "PENDING"  # PENDING | APPROVED | REJECTED | ESCALATED
    slack_channel: str = "#cx-approvals"
    slack_card_preview: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    decided_at: Optional[datetime] = None
    decided_by: Optional[str] = None
    decision_notes: Optional[str] = None

class HITLDecisionRequest(BaseModel):
    approval_id: str
    decision: str  # APPROVE | REJECT | ESCALATE
    decided_by: str = "CX_Manager_Admin"
    notes: Optional[str] = None

class HITLDecisionResult(BaseModel):
    approval_id: str
    status: str
    message: str
    executed_action: Optional[str] = None
    execution_timestamp: datetime = Field(default_factory=datetime.utcnow)

class EpisodicMemoryItem(BaseModel):
    memory_id: str = Field(default_factory=lambda: f"mem_{uuid.uuid4().hex[:8]}")
    event_summary: str
    complaint_type: str
    resolution_strategy: str
    cost_usd: float
    similarity_score: float = 0.0
    resolved_successfully: bool = True
    churn_prevented: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)

class MemoryQueryRequest(BaseModel):
    query_text: str
    complaint_type: Optional[str] = None
    top_k: int = 3
    min_similarity: float = 0.50

class MemoryQueryResultItem(BaseModel):
    memory_id: str
    event_summary: str
    complaint_type: str
    resolution_strategy: str
    cost_usd: float
    similarity_score: float
    churn_prevented: bool

class ToolCallRequest(BaseModel):
    tool_name: str
    parameters: Dict[str, Any] = Field(default_factory=dict)

class ToolCallResponse(BaseModel):
    tool_name: str
    status: str
    output: Dict[str, Any]
    execution_time_ms: float

class SwarmStatusResponse(BaseModel):
    orchestrator_version: str = "7.0.0-SWARM"
    active_agents: List[str]
    memory_stats: Dict[str, Any]
    hitl_pending_count: int
    total_events_processed: int

# =============================================================================
# VERSION 9.0: FRONTIER INTELLIGENCE DATA CONTRACTS
# =============================================================================

class SpatialTelemetryRequest(BaseModel):
    session_id: str = Field(default_factory=lambda: f"spat_{uuid.uuid4().hex[:8]}")
    tenant_id: str = "tenant_enterprise_01"
    user_id: str = "spatial_user_anon"
    platform: str = "Apple Vision Pro"
    dwell_time_focused_sec: float = 2.4
    total_scene_time_sec: float = 5.0
    pupil_dilation_delta_mm: float = 0.65
    rejection_velocity_m_s: float = 0.4
    audio_valence: float = 0.35
    coordinates: Dict[str, float] = Field(default_factory=lambda: {"x": 0.25, "y": 0.5, "z": 0.8})

class SpatialTelemetryResponse(BaseModel):
    session_id: str
    tenant_id: str
    gaze_sentiment_index: float
    interaction_rejection_velocity: float
    dwell_to_dislike_ratio: float
    aversion_detected: bool
    attention_engagement_level: str
    spatial_cluster_id: str
    heatmap_point: Dict[str, Any]
    processing_latency_ms: float

class BiometricProcessRequest(BaseModel):
    tenant_id: str = "tenant_enterprise_01"
    session_id: str = Field(default_factory=lambda: f"bio_{uuid.uuid4().hex[:8]}")
    participant_id: str = "participant_optin_01"
    opt_in_consent: bool = True
    gsr_microsiemens: float = 3.2
    gsr_delta_300ms: float = 0.4
    hrv_rmssd_ms: float = 38.0
    thermal_facial_temp_c: float = 36.7
    periorbital_delta_c: float = 0.1

class BiometricProcessResponse(BaseModel):
    session_id: str
    tenant_id: str
    participant_id: str
    consent_valid: bool
    filtered_gsr: float
    filtered_hrv_rmssd: float
    biometric_stress_score: float
    physiological_arousal: float
    physiological_valence: float
    arousal_spike_detected: bool
    frustration_escalation: bool
    quadrant: str
    processing_latency_ms: float

class PQCTokenizeRequest(BaseModel):
    tenant_id: str = "tenant_enterprise_01"
    raw_pii: str = "john.doe@enterprise.com"

class PQCTokenizeResponse(BaseModel):
    tenant_id: str
    token: str
    algorithm: str = "HMAC-SHA3-512 (Post-Quantum Safe)"

class PQCEncryptRequest(BaseModel):
    tenant_id: str = "tenant_enterprise_01"
    plaintext_payload: str = "Confidential Brand Intelligence Metrics"
    force_key_rotation: bool = False

class PQCEncryptResponse(BaseModel):
    status: str
    algorithm: str
    key_id: str
    ciphertext_b64: str
    nonce_b64: str
    auth_tag_b64: str
    kyber_encapsulation_token: str
    timestamp: float

class DisparateImpactRequest(BaseModel):
    unprotected_total: int = 1000
    unprotected_negatives: int = 200
    protected_total: int = 800
    protected_negatives: int = 190
    unprotected_name: str = "Majority Demographic"
    protected_name: str = "Protected Demographic"

class DisparateImpactResponse(BaseModel):
    unprotected_group: Dict[str, Any]
    protected_group: Dict[str, Any]
    disparate_impact_ratio: float
    four_fifths_rule_passed: bool
    alert_triggered: bool
    remediation_recommendation: Optional[str] = None

class ComplianceStatusResponse(BaseModel):
    governance_version: str
    eu_ai_act_compliance_status: str
    monitored_models_count: int
    total_audit_blocks: int
    ledger_integrity_verified: bool
    active_risk_tiers: Dict[str, int]
    last_audit_timestamp: float

class GraphRAGCausalQueryRequest(BaseModel):
    tenant_id: str = "tenant_enterprise_01"
    sentiment_threshold: float = -0.6
    query_text: Optional[str] = None

class GraphRAGCausalQueryResponse(BaseModel):
    tenant_id: str
    query_text: Optional[str] = None
    cypher_query_executed: str
    causal_findings: List[Dict[str, Any]]
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]
    traversal_hops: int
    execution_time_ms: float

class V9EventOrchestrateRequest(BaseModel):
    event_id: str = Field(default_factory=lambda: f"evt_v9_{uuid.uuid4().hex[:8]}")
    tenant_id: str = "tenant_enterprise_01"
    text_content: str
    gsr_microsiemens: Optional[float] = None
    hrv_rmssd_ms: Optional[float] = None
    thermal_facial_temp_c: Optional[float] = None
    gaze_dwell_time_sec: Optional[float] = None
    pupil_dilation_mm: Optional[float] = None
    rejection_velocity_m_s: Optional[float] = None

class V9EventOrchestrateResponse(BaseModel):
    status: str
    pqc_token: str
    biometric_stress_score: float
    spatial_engagement_index: float
    eu_ai_act_compliance: Dict[str, Any]
    causal_graph_insights: List[str]
    processing_latency_ms: float

# =============================================================================
# VERSION 10.0: AUTONOMOUS ECOSYSTEM & NEUROMORPHIC MATRIX CONTRACTS
# =============================================================================

class NeuromorphicInferRequest(BaseModel):
    event_id: str = Field(default_factory=lambda: f"snn_{uuid.uuid4().hex[:8]}")
    raw_text: str = "Package delayed due to port congestion and severe weather."
    spike_train: Optional[List[float]] = None

class NeuromorphicInferResponse(BaseModel):
    event_id: str
    sentiment_label: str
    polarity_score: float
    confidence: float
    neuromorphic_latency_ms: float
    total_spikes_emitted: int
    firing_rate_hz: float
    membrane_trajectory: List[float]

class EvolutionDriftRequest(BaseModel):
    current_f1_score: float = 0.86
    custom_prompt_template: Optional[str] = None

class EvolutionDriftResponse(BaseModel):
    status: str
    original_f1: float
    achieved_f1: float
    prompt_diff: str
    active_prompt: str

class ZKPProveRequest(BaseModel):
    tenant_id: str = "tenant_enterprise_01"
    raw_sentiment_scores: List[float] = Field(default_factory=lambda: [0.45, 0.38, 0.52, -0.10, 0.60])
    min_events_threshold: int = 10000

class ZKPProveResponse(BaseModel):
    proof_id: str
    tenant_id: str
    circuit_name: str
    proof_a: str
    proof_b: str
    proof_c: str
    public_inputs: Dict[str, Any]
    verification_key_id: str

class ZKPVerifyRequest(BaseModel):
    proof_id: str
    tenant_id: str
    proof_a: str
    proof_b: str
    proof_c: str
    public_inputs: Dict[str, Any]
    verification_key_id: str = "vk_enterprise_groth16_2026"

class ZKPVerifyResponse(BaseModel):
    proof_id: str
    is_valid: bool
    verification_latency_ms: float
    statement_proven: str
    zero_leakage_confirmed: bool

class PlanetaryMacroRequest(BaseModel):
    sentiment_neg_rate: float = 0.35
    text_payload: Optional[str] = "Port congestion in Long Beach causing severe shipping delays."

class PlanetaryMacroResponse(BaseModel):
    tenant_id: str
    mcci_index: float
    macro_risk_level: str
    correlation_breakdown: Dict[str, float]
    planetary_snapshot: Dict[str, Any]
    product_sensitivities: List[Dict[str, Any]]
    recommended_hedging_action: str

class SyntheticSwarmRequest(BaseModel):
    proposal_concept: str = "Introducing a $15/month spatial showroom concierge subscription."
    custom_sample_size: int = 100000

class SyntheticSwarmResponse(BaseModel):
    simulation_id: str
    proposal_concept: str
    total_agents_simulated: int
    overall_sentiment_score: float
    overall_purchase_intent_pct: float
    real_world_correlation_confidence_pct: float
    cohort_results: List[Dict[str, Any]]
    interactive_discussion_transcript: List[Dict[str, Any]]
    strategic_verdict: str
    simulation_duration_ms: float

class V10OrchestrateRequest(BaseModel):
    event_id: str = Field(default_factory=lambda: f"evt_v10_{uuid.uuid4().hex[:8]}")
    tenant_id: str = "tenant_global_corp"
    spike_train: Optional[List[float]] = Field(default_factory=lambda: [0.8, 1.2, 0.4, 0.9, 1.1])
    raw_payload: str = "Package delayed due to port congestion and bad weather."

class V10OrchestrateResponse(BaseModel):
    event_id: str
    neuromorphic_latency_ms: float
    sentiment_label: str
    zk_proof_valid: bool
    macro_risk_index: float
    synthetic_swarm_alignment: float



