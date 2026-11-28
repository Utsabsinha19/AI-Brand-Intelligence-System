from collections import deque
from typing import Dict, Any, Optional
import math


class MLDiagnosticsTracker:
    """
    Production ML Model Observability Tracker:
    Tracks rolling inference latency percentiles (P50/P95/P99),
    predicted class distribution, mean confidence, and entropy-based drift status.
    """

    def __init__(self, window_size: int = 500):
        self.latencies_ms = deque(maxlen=window_size)
        self.confidences = deque(maxlen=window_size)
        self.class_counts: Dict[str, int] = {"Positive": 0, "Neutral": 0, "Negative": 0}
        self.total_inferences = 0

    def record_inference(self, model_name: str, label: str, confidence: float, latency_ms: float):
        self.total_inferences += 1
        self.latencies_ms.append(latency_ms)
        self.confidences.append(confidence)
        self.class_counts[label] = self.class_counts.get(label, 0) + 1

    def _percentile(self, sorted_vals: list, p: float) -> float:
        if not sorted_vals:
            return 0.0
        idx = min(len(sorted_vals) - 1, max(0, int(math.ceil((p / 100.0) * len(sorted_vals))) - 1))
        return round(sorted_vals[idx], 4)

    def get_summary(self) -> Dict[str, Any]:
        sorted_lat = sorted(self.latencies_ms)
        mean_conf = round(sum(self.confidences) / len(self.confidences), 4) if self.confidences else 0.0
        neg_ratio = self.class_counts.get("Negative", 0) / max(self.total_inferences, 1)
        drift_status = "ELEVATED_NEGATIVE_SHIFT" if (self.total_inferences >= 20 and neg_ratio > 0.65) else "HEALTHY"

        return {
            "total_inferences": self.total_inferences,
            "latency_p50_ms": self._percentile(sorted_lat, 50),
            "latency_p95_ms": self._percentile(sorted_lat, 95),
            "latency_p99_ms": self._percentile(sorted_lat, 99),
            "mean_confidence": mean_conf,
            "class_distribution": dict(self.class_counts),
            "drift_status": drift_status,
        }


_diagnostics_instance: Optional[MLDiagnosticsTracker] = None


def get_ml_diagnostics() -> MLDiagnosticsTracker:
    global _diagnostics_instance
    if _diagnostics_instance is None:
        _diagnostics_instance = MLDiagnosticsTracker()
    return _diagnostics_instance
