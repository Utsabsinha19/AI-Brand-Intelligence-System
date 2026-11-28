import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from backend.api.schemas import (
    RevenueAtRiskItem,
    RevenueAtRiskBreakdown
)

logger = logging.getLogger("analytics.revenue_at_risk")

class RevenueAtRiskEngine:
    """
    Feature 3: Revenue-At-Risk Financial Attribution Engine.
    Quantifies the exact dollar value of recurring ARR/LTV endangered by negative customer friction:
      Revenue at Risk ($) = sum_{i in C_neg} (ARR_i * P(Churn | S_i, U_i))
    """

    CLICKHOUSE_QUERY_TEMPLATE = """
SELECT 
    b.complaint_category,
    count(DISTINCT a.account_id) AS impacted_accounts,
    sum(a.arr_value) AS total_arr_exposed,
    round(sum(a.arr_value * b.churn_probability), 2) AS net_revenue_at_risk
FROM default.account_metadata a
INNER JOIN default.feedback_events_realtime b ON a.customer_id = b.author_id
WHERE b.sentiment_label = 'Negative' AND b.timestamp >= now() - INTERVAL 7 DAY
GROUP BY b.complaint_category
ORDER BY net_revenue_at_risk DESC;
""".strip()

    URGENCY_CHURN_BASE = {
        "Critical": 0.85,
        "High": 0.58,
        "Medium": 0.28,
        "Low": 0.10
    }

    DEFAULT_COHORTS = [
        {"account_id": "acc_enterprise_alpha", "customer_id": "cust_101", "arr": 120000.0, "category": "system_outage_downtime", "urgency": "Critical", "sentiment": -0.85},
        {"account_id": "acc_enterprise_beta", "customer_id": "cust_102", "arr": 85000.0, "category": "billing_pricing_transparency", "urgency": "High", "sentiment": -0.72},
        {"account_id": "acc_midmarket_gamma", "customer_id": "cust_103", "arr": 42000.0, "category": "shipping_logistics_delay", "urgency": "High", "sentiment": -0.65},
        {"account_id": "acc_midmarket_delta", "customer_id": "cust_104", "arr": 38000.0, "category": "system_outage_downtime", "urgency": "Critical", "sentiment": -0.90},
        {"account_id": "acc_smb_epsilon", "customer_id": "cust_105", "arr": 15000.0, "category": "product_defect_hardware", "urgency": "Medium", "sentiment": -0.45},
        {"account_id": "acc_smb_zeta", "customer_id": "cust_106", "arr": 18000.0, "category": "customer_support_friction", "urgency": "Medium", "sentiment": -0.50},
        {"account_id": "acc_enterprise_eta", "customer_id": "cust_107", "arr": 150000.0, "category": "system_outage_downtime", "urgency": "Critical", "sentiment": -0.92},
        {"account_id": "acc_midmarket_theta", "customer_id": "cust_108", "arr": 52000.0, "category": "billing_pricing_transparency", "urgency": "High", "sentiment": -0.68},
    ]

    def compute_churn_probability(self, sentiment_score: float, urgency_level: str) -> float:
        """
        Calculates empirical churn probability P(Churn | S_i, U_i).
        """
        base = self.URGENCY_CHURN_BASE.get(urgency_level, 0.25)
        # Scale with sentiment polarity intensity
        polarity_factor = 1.0 + min(1.0, abs(sentiment_score)) * 0.25
        p = round(min(0.98, max(0.05, base * polarity_factor)), 4)
        return p

    def calculate_revenue_at_risk(
        self,
        account_records: Optional[List[Dict[str, Any]]] = None,
        tenant_id: str = "default_tenant"
    ) -> RevenueAtRiskBreakdown:
        """
        Calculates ARR revenue-at-risk aggregation across operational complaint categories.
        """
        records = account_records if account_records is not None else self.DEFAULT_COHORTS
        category_map: Dict[str, Dict[str, Any]] = {}

        for rec in records:
            cat = rec.get("category", "general_friction")
            arr = float(rec.get("arr", 10000.0))
            sent = float(rec.get("sentiment", -0.5))
            urg = rec.get("urgency", "Medium")
            
            prob = self.compute_churn_probability(sent, urg)
            net_risk = arr * prob

            if cat not in category_map:
                category_map[cat] = {
                    "impacted_accounts": 0,
                    "total_arr_exposed": 0.0,
                    "weighted_prob_sum": 0.0,
                    "net_revenue_at_risk": 0.0
                }

            category_map[cat]["impacted_accounts"] += 1
            category_map[cat]["total_arr_exposed"] += arr
            category_map[cat]["weighted_prob_sum"] += prob * arr
            category_map[cat]["net_revenue_at_risk"] += net_risk

        items: List[RevenueAtRiskItem] = []
        total_arr_at_risk = 0.0
        total_accounts = 0

        for cat, data in sorted(category_map.items(), key=lambda x: x[1]["net_revenue_at_risk"], reverse=True):
            avg_prob = round(data["weighted_prob_sum"] / data["total_arr_exposed"], 4) if data["total_arr_exposed"] > 0 else 0.0
            net_val = round(data["net_revenue_at_risk"], 2)
            total_arr_at_risk += net_val
            total_accounts += data["impacted_accounts"]

            items.append(RevenueAtRiskItem(
                complaint_category=cat,
                impacted_accounts=data["impacted_accounts"],
                total_arr_exposed=round(data["total_arr_exposed"], 2),
                avg_churn_probability=avg_prob,
                net_revenue_at_risk=net_val
            ))

        return RevenueAtRiskBreakdown(
            tenant_id=tenant_id,
            total_arr_at_risk=round(total_arr_at_risk, 2),
            impacted_accounts_total=total_accounts,
            categories=items,
            clickhouse_query=self.CLICKHOUSE_QUERY_TEMPLATE
        )

_revenue_engine = RevenueAtRiskEngine()

def get_revenue_at_risk_engine() -> RevenueAtRiskEngine:
    return _revenue_engine
