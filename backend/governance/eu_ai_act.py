import time
import hashlib
import json
import logging
from enum import Enum
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger("governance.eu_ai_act")


class RiskTier(str, Enum):
    UNACCEPTABLE = "Prohibited / Unacceptable Risk"  # Subliminal manipulation, social scoring
    HIGH = "High Risk (Annex III)"                  # Biometric emotion recognition, critical systems
    LIMITED = "Limited Risk (Transparency)"         # Conversational agents, synthetic content
    MINIMAL = "Minimal / Low Risk"                  # General sentiment, topic categorization


class ModelCard(BaseModel):
    model_id: str
    model_name: str
    version: str
    architecture: str
    risk_tier: RiskTier
    intended_use: str
    training_data_lineage: str
    carbon_footprint_kg_co2: float
    accuracy_score: float
    latency_p95_ms: float
    conformity_assessment_status: str  # "CERTIFIED_COMPLIANT", "AUDIT_PENDING", "NON_COMPLIANT"
    governance_framework: str = "EU AI Act (Regulation 2024/1689) + ISO/IEC 42001"
    last_audited_timestamp: float = Field(default_factory=time.time)


class DemographicGroupMetrics(BaseModel):
    group_name: str
    total_evaluations: int
    negative_classifications: int
    negative_rate: float


class DisparateImpactEvaluation(BaseModel):
    unprotected_group: DemographicGroupMetrics
    protected_group: DemographicGroupMetrics
    disparate_impact_ratio: float  # P(Neg | Unprotected) / P(Neg | Protected)
    four_fifths_rule_passed: bool  # True if 0.80 <= DI <= 1.25
    alert_triggered: bool
    remediation_recommendation: Optional[str] = None
    evaluated_at: float = Field(default_factory=time.time)


class AuditLedgerBlock(BaseModel):
    block_index: int
    timestamp: float
    action: str
    model_id: str
    tenant_id: str
    details: Dict[str, Any]
    previous_hash: str
    current_hash: str


class GovernanceStatus(BaseModel):
    governance_version: str = "v9.0-EU-AI-ACT-AUTOMATED"
    eu_ai_act_compliance_status: str  # "HEALTHY_COMPLIANT" | "ALERT_TRIGGERED"
    monitored_models_count: int
    total_audit_blocks: int
    ledger_integrity_verified: bool
    active_risk_tiers: Dict[str, int]
    last_audit_timestamp: float


class EUAIActGovernanceEngine:
    """
    Autonomous EU AI Act & Global AI Governance Engine (v9.0).
    Continuous real-time risk auditing, automated model card generation,
    disparate impact bias validation (80% rule), and immutable SHA3-512 audit ledger.
    """

    def __init__(self):
        logger.info("Initializing v9.0 Autonomous EU AI Act Governance Engine...")
        self._model_registry: Dict[str, ModelCard] = {}
        self._audit_ledger: List[AuditLedgerBlock] = []
        self._initialize_baseline_models()
        self._initialize_genesis_block()

    def _initialize_genesis_block(self):
        genesis_details = {"event": "GENESIS_GOVERNANCE_LEDGER", "framework": "ISO/IEC 42001 + EU AI Act"}
        genesis_hash = hashlib.sha3_512(b"GENESIS_BLOCK_BRANDSYNAPSE_V9_GOVERNANCE").hexdigest()
        genesis_block = AuditLedgerBlock(
            block_index=0,
            timestamp=time.time(),
            action="GENESIS",
            model_id="system_root",
            tenant_id="global_enclave",
            details=genesis_details,
            previous_hash="0" * 64,
            current_hash=genesis_hash
        )
        self._audit_ledger.append(genesis_block)

    def _initialize_baseline_models(self):
        models = [
            ModelCard(
                model_id="model_hybrid_sentiment",
                model_name="VADER + RoBERTa Hybrid Classifier",
                version="3.2.0",
                architecture="Transformer + Lexical Ensemble",
                risk_tier=RiskTier.MINIMAL,
                intended_use="Consumer review sentiment scoring and polarity analysis",
                training_data_lineage="Curated E-Commerce & Social Feedback Dataset v4.2",
                carbon_footprint_kg_co2=0.042,
                accuracy_score=0.938,
                latency_p95_ms=38.5,
                conformity_assessment_status="CERTIFIED_COMPLIANT"
            ),
            ModelCard(
                model_id="model_biometric_fusion",
                model_name="Multimodal Biometric Emotion Classifier",
                version="9.0.1",
                architecture="GSR/HRV/Thermal Physiological Mapping Engine",
                risk_tier=RiskTier.HIGH,
                intended_use="Opt-in consumer emotional engagement and frustration crisis detection",
                training_data_lineage="PhysioNet Clinical & Lab Synthetic Baseline Calibration DB",
                carbon_footprint_kg_co2=0.015,
                accuracy_score=0.912,
                latency_p95_ms=18.2,
                conformity_assessment_status="CERTIFIED_COMPLIANT"
            ),
            ModelCard(
                model_id="model_spatial_gsi",
                model_name="Spatial Computing Eye-Tracking & GSI Engine",
                version="9.0.0",
                architecture="OpenXR Gaze Vector & Prosody Fusion",
                risk_tier=RiskTier.LIMITED,
                intended_use="Virtual showroom 3D visual attention and interaction telemetry",
                training_data_lineage="Spatial XR Synthetic Interaction Dataset v1.0",
                carbon_footprint_kg_co2=0.021,
                accuracy_score=0.925,
                latency_p95_ms=12.4,
                conformity_assessment_status="CERTIFIED_COMPLIANT"
            ),
            ModelCard(
                model_id="model_agent_cx",
                model_name="Autonomous CX Remediation Agent",
                version="7.2.0",
                architecture="Hierarchical State Machine + HITL Safety Guardrails",
                risk_tier=RiskTier.LIMITED,
                intended_use="Automated refund vouchers and dispute resolution",
                training_data_lineage="Enterprise Zendesk & Salesforce historical resolutions",
                carbon_footprint_kg_co2=0.035,
                accuracy_score=0.946,
                latency_p95_ms=45.0,
                conformity_assessment_status="CERTIFIED_COMPLIANT"
            )
        ]
        for m in models:
            self._model_registry[m.model_id] = m

    def append_audit_block(self, action: str, model_id: str, tenant_id: str, details: Dict[str, Any]) -> AuditLedgerBlock:
        """
        Appends an immutable cryptographically chained audit block to the ledger.
        Block Hash = SHA3-512(prev_hash || block_index || timestamp || action || details_json)
        """
        prev_block = self._audit_ledger[-1]
        block_idx = len(self._audit_ledger)
        ts = time.time()
        
        details_str = json.dumps(details, sort_keys=True)
        chain_payload = f"{prev_block.current_hash}:{block_idx}:{ts}:{action}:{model_id}:{tenant_id}:{details_str}"
        block_hash = hashlib.sha3_512(chain_payload.encode("utf-8")).hexdigest()

        new_block = AuditLedgerBlock(
            block_index=block_idx,
            timestamp=ts,
            action=action,
            model_id=model_id,
            tenant_id=tenant_id,
            details=details,
            previous_hash=prev_block.current_hash,
            current_hash=block_hash
        )
        self._audit_ledger.append(new_block)
        return new_block

    def verify_ledger_integrity(self) -> bool:
        """
        Traverses the entire cryptographic audit ledger to verify that no block hashes have been tampered with.
        """
        for i in range(1, len(self._audit_ledger)):
            curr = self._audit_ledger[i]
            prev = self._audit_ledger[i - 1]
            
            if curr.previous_hash != prev.current_hash:
                logger.error(f"Ledger integrity violation at block {i}: previous_hash mismatch.")
                return False
                
            details_str = json.dumps(curr.details, sort_keys=True)
            reconstructed_payload = f"{prev.current_hash}:{curr.block_index}:{curr.timestamp}:{curr.action}:{curr.model_id}:{curr.tenant_id}:{details_str}"
            expected_hash = hashlib.sha3_512(reconstructed_payload.encode("utf-8")).hexdigest()
            
            if curr.current_hash != expected_hash:
                logger.error(f"Ledger integrity violation at block {i}: current_hash mismatch.")
                return False

        return True

    def calculate_disparate_impact(
        self,
        unprotected_total: int,
        unprotected_negatives: int,
        protected_total: int,
        protected_negatives: int,
        unprotected_name: str = "Majority Group",
        protected_name: str = "Protected Sub-Group"
    ) -> DisparateImpactEvaluation:
        """
        Evaluates Algorithmic Fairness via the EEOC / US FTC 80% Rule (Four-Fifths Rule):
        DI = P(Negative | Unprotected) / P(Negative | Protected)
        Alert triggered if DI < 0.80 or DI > 1.25.
        """
        u_rate = unprotected_negatives / max(unprotected_total, 1)
        p_rate = protected_negatives / max(protected_total, 1)

        # Disparate Impact Ratio
        if p_rate == 0:
            di_ratio = 1.0 if u_rate == 0 else 2.0
        else:
            di_ratio = u_rate / p_rate

        di_ratio = round(di_ratio, 3)
        passed = 0.80 <= di_ratio <= 1.25
        alert = not passed

        recommendation = None
        if alert:
            if di_ratio < 0.80:
                recommendation = f"Adverse disparate impact detected against {protected_name} (DI = {di_ratio:.2f} < 0.80). Recalibrate classification threshold or apply demographic parity weighting."
            else:
                recommendation = f"Unfavorable bias skew detected against {unprotected_name} (DI = {di_ratio:.2f} > 1.25). Verify representation across baseline training corpus."

        # Record audit block
        self.append_audit_block(
            action="DISPARATE_IMPACT_CHECK",
            model_id="model_hybrid_sentiment",
            tenant_id="system_governance",
            details={
                "di_ratio": di_ratio,
                "passed": passed,
                "alert": alert,
                "protected_group": protected_name,
                "unprotected_group": unprotected_name
            }
        )

        return DisparateImpactEvaluation(
            unprotected_group=DemographicGroupMetrics(
                group_name=unprotected_name,
                total_evaluations=unprotected_total,
                negative_classifications=unprotected_negatives,
                negative_rate=round(u_rate, 4)
            ),
            protected_group=DemographicGroupMetrics(
                group_name=protected_name,
                total_evaluations=protected_total,
                negative_classifications=protected_negatives,
                negative_rate=round(p_rate, 4)
            ),
            disparate_impact_ratio=di_ratio,
            four_fifths_rule_passed=passed,
            alert_triggered=alert,
            remediation_recommendation=recommendation
        )

    def evaluate_model_confidence_boundary(self, model_id: str, confidence_score: float, threshold: float = 0.65) -> Dict[str, Any]:
        """
        Monitors model prediction confidence against escalation boundaries (EU AI Act Article 14).
        """
        escalate_to_human = confidence_score < threshold
        if escalate_to_human:
            self.append_audit_block(
                action="HUMAN_OVERSIGHT_ESCALATION",
                model_id=model_id,
                tenant_id="system_governance",
                details={"confidence": round(confidence_score, 3), "threshold": threshold, "reason": "LOW_CONFIDENCE_DRIFT"}
            )
        return {
            "model_id": model_id,
            "confidence_score": round(confidence_score, 3),
            "boundary_threshold": threshold,
            "escalate_to_human_oversight": escalate_to_human,
            "compliance_action": "TRIGGER_HUMAN_IN_THE_LOOP" if escalate_to_human else "AUTOMATIC_PASS"
        }

    def get_model_card(self, model_id: str) -> Optional[ModelCard]:
        return self._model_registry.get(model_id)

    def list_model_cards(self) -> List[ModelCard]:
        return list(self._model_registry.values())

    def get_audit_ledger(self, limit: int = 100) -> List[AuditLedgerBlock]:
        return self._audit_ledger[-limit:]

    def get_compliance_status(self) -> GovernanceStatus:
        verified = self.verify_ledger_integrity()
        risk_counts = {
            RiskTier.UNACCEPTABLE.value: 0,
            RiskTier.HIGH.value: 0,
            RiskTier.LIMITED.value: 0,
            RiskTier.MINIMAL.value: 0
        }
        for m in self._model_registry.values():
            risk_counts[m.risk_tier.value] = risk_counts.get(m.risk_tier.value, 0) + 1

        return GovernanceStatus(
            governance_version="v9.0-EU-AI-ACT-AUTOMATED",
            eu_ai_act_compliance_status="HEALTHY_COMPLIANT" if verified else "INTEGRITY_ALERT",
            monitored_models_count=len(self._model_registry),
            total_audit_blocks=len(self._audit_ledger),
            ledger_integrity_verified=verified,
            active_risk_tiers=risk_counts,
            last_audit_timestamp=self._audit_ledger[-1].timestamp if self._audit_ledger else time.time()
        )


_governance_instance: Optional[EUAIActGovernanceEngine] = None

def get_governance_engine() -> EUAIActGovernanceEngine:
    global _governance_instance
    if _governance_instance is None:
        _governance_instance = EUAIActGovernanceEngine()
    return _governance_instance
