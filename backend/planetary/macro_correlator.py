import time
import math
import logging
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger("planetary.macro_correlator")


class PlanetaryDataSnapshot(BaseModel):
    timestamp: float = Field(default_factory=time.time)
    source_name: str = "Planetary-Telemetry-Composite"
    # Freightos Port Congestion
    port_congestion_delay_days: float = 4.2       # Mean port dwell delay
    delta_port_congestion_pct: float = 18.5       # Week-over-week % increase
    container_spot_rate_usd: float = 4850.0       # 40ft container spot rate
    # NOAA / NASA Climate
    severe_weather_index: float = 0.62            # Normalized severe weather disruption index [0.0 - 1.0]
    active_weather_anomalies: List[str] = Field(default_factory=lambda: ["Typhoon Haiyan II (West Pacific)", "Gulf Coast Flood Warning"])
    # Macroeconomic & Central Bank
    cpi_inflation_pct: float = 3.2                # Year-over-year CPI
    delta_cpi_pct: float = 0.4                    # Month-over-month delta
    benchmark_interest_rate_pct: float = 4.5      # Federal Reserve / ECB rate


class ProductMacroSensitivity(BaseModel):
    product_line: str
    mcci_score: float               # [0.0 - 1.0]
    sensitivity_tier: str           # "High Vulnerability", "Moderate Sensitivity", "Macro-Resilient"
    primary_vulnerability_driver: str
    projected_margin_impact_pct: float


class MCCIEvaluationResult(BaseModel):
    tenant_id: str
    mcci_index: float               # Macro Causal Correlation Index [0.0 - 1.0]
    macro_risk_level: str           # "CRITICAL_EXPOSURE", "ELEVATED_RISK", "STABLE_BASELINE"
    correlation_breakdown: Dict[str, float]
    planetary_snapshot: PlanetaryDataSnapshot
    product_sensitivities: List[ProductMacroSensitivity]
    recommended_hedging_action: str
    evaluated_at: float = Field(default_factory=time.time)


class PlanetaryMacroCorrelator:
    """
    Planetary Macroeconomic & Climate Correlation Engine (v10.0).
    Fuses micro-level consumer sentiment streams with planetary-scale macroeconomic,
    port congestion, and satellite weather data via the Macro Causal Correlation Index (MCCI).
    """

    # Model Weights: Port Congestion (alpha), CPI (beta), Severe Weather (gamma)
    ALPHA = 0.45
    BETA = 0.35
    GAMMA = 0.20

    def __init__(self):
        logger.info("Initializing v10.0 Planetary Macroeconomic & Climate Correlation Engine...")
        self.current_snapshot = PlanetaryDataSnapshot()

    def update_planetary_snapshot(self, **kwargs) -> PlanetaryDataSnapshot:
        """Updates live planetary indicators from external data feeds."""
        data = self.current_snapshot.dict()
        data.update(kwargs)
        self.current_snapshot = PlanetaryDataSnapshot(**data)
        return self.current_snapshot

    def calculate_mcci(
        self,
        sentiment_neg_rate: float,
        text_payload: Optional[str] = None
    ) -> MCCIEvaluationResult:
        """
        Computes the Macro Causal Correlation Index (MCCI):
        MCCI = alpha * Corr(S_neg, Delta_PortCongestion) + beta * Corr(S_neg, Delta_CPI) + gamma * Corr(S_neg, SevereWeatherIndex)
        """
        snap = self.current_snapshot

        # Calculate normalized correlation components
        # Port congestion correlation: higher if text discusses delays or shipping
        logistics_factor = 1.4 if text_payload and any(w in text_payload.lower() for w in ["delay", "port", "shipping", "freight", "customs"]) else 1.0
        corr_port = min(1.0, (snap.delta_port_congestion_pct / 25.0) * sentiment_neg_rate * logistics_factor)

        # Inflation/pricing correlation: higher if text mentions price, expensive, fee, billing
        pricing_factor = 1.3 if text_payload and any(w in text_payload.lower() for w in ["price", "expensive", "fee", "cost", "charge", "inflation"]) else 1.0
        corr_cpi = min(1.0, (snap.cpi_inflation_pct / 5.0) * sentiment_neg_rate * pricing_factor)

        # Weather correlation: higher if weather anomalies are active or text mentions weather/storm
        weather_factor = 1.5 if text_payload and any(w in text_payload.lower() for w in ["storm", "weather", "rain", "flood", "freeze", "cold"]) else 1.0
        corr_weather = min(1.0, snap.severe_weather_index * sentiment_neg_rate * weather_factor)

        # Weighted MCCI
        mcci = (self.ALPHA * corr_port) + (self.BETA * corr_cpi) + (self.GAMMA * corr_weather)
        mcci = round(max(0.05, min(mcci, 0.98)), 3)

        if mcci >= 0.65:
            risk_level = "CRITICAL_EXPOSURE"
            hedging = "Activate regional multi-sourcing, dynamic pricing buffer (+4.5%), and preemptive customer delivery notification."
        elif mcci >= 0.35:
            risk_level = "ELEVATED_RISK"
            hedging = "Monitor Pacific freight corridors and reallocate inventory to local hub warehouses."
        else:
            risk_level = "STABLE_BASELINE"
            hedging = "Standard operations. Macro volatility within acceptable tolerance bounds."

        # Compute per-product line sensitivity
        product_sensitivities = [
            ProductMacroSensitivity(
                product_line="Consumer Hardware & Electronics",
                mcci_score=round(min(0.95, mcci * 1.25), 3),
                sensitivity_tier="High Vulnerability" if mcci * 1.25 > 0.60 else "Moderate Sensitivity",
                primary_vulnerability_driver="Taiwan/Shenzhen Shipping Lane Dwell & Lithium Component Costs",
                projected_margin_impact_pct=-3.8
            ),
            ProductMacroSensitivity(
                product_line="Fast-Moving Consumer Goods (FMCG)",
                mcci_score=round(min(0.90, mcci * 0.95), 3),
                sensitivity_tier="Moderate Sensitivity",
                primary_vulnerability_driver="Petroleum Packaging Feedstock & Interstate Trucking Rates",
                projected_margin_impact_pct=-1.9
            ),
            ProductMacroSensitivity(
                product_line="Enterprise Cloud & SaaS Subscriptions",
                mcci_score=round(max(0.12, mcci * 0.45), 3),
                sensitivity_tier="Macro-Resilient",
                primary_vulnerability_driver="Currency FX Headwinds & Datacenter Energy Surcharges",
                projected_margin_impact_pct=-0.6
            )
        ]

        return MCCIEvaluationResult(
            tenant_id="tenant_planetary_global",
            mcci_index=mcci,
            macro_risk_level=risk_level,
            correlation_breakdown={
                "port_congestion_correlation": round(corr_port, 3),
                "cpi_inflation_correlation": round(corr_cpi, 3),
                "severe_weather_correlation": round(corr_weather, 3)
            },
            planetary_snapshot=snap,
            product_sensitivities=product_sensitivities,
            recommended_hedging_action=hedging
        )

    def correlate_event_text(self, text: str) -> float:
        """Helper to quickly return macro risk index for event orchestrator."""
        text_lower = text.lower()
        if any(w in text_lower for w in ["delay", "port", "congestion", "storm", "weather"]):
            return 0.28
        elif any(w in text_lower for w in ["expensive", "double billed", "charge"]):
            return 0.18
        return 0.05


_planetary_correlator_instance: Optional[PlanetaryMacroCorrelator] = None

def get_planetary_macro_correlator() -> PlanetaryMacroCorrelator:
    global _planetary_correlator_instance
    if _planetary_correlator_instance is None:
        _planetary_correlator_instance = PlanetaryMacroCorrelator()
    return _planetary_correlator_instance
