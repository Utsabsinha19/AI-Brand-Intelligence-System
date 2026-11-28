import time
import math
from typing import Dict, List, Any, Optional
from collections import defaultdict, deque
from dataclasses import dataclass, asdict

@dataclass
class TopicVelocityResult:
    topic_name: str
    velocity: float
    z_score: float
    is_anomaly: bool
    current_count: int = 0
    prior_count: int = 0
    baseline_mean: float = 0.0
    baseline_sigma: float = 0.0
    status: str = "NORMAL"

    def __getitem__(self, key):
        return getattr(self, key)

    def get(self, key, default=None):
        return getattr(self, key, default)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

class TopicVelocityTracker:
    """
    Real-Time Topic Velocity (dTopic/dt) & Statistical Anomaly Detector.
    Calculates rate of change of topic mention frequency over rolling windows:
    Velocity = (N_t - N_{t - Delta t}) / Delta t
    Flags anomaly spikes when velocity exceeds 3.0 standard deviations (3.0 sigma).
    """
    def __init__(self, window_seconds: float = 300.0, window_minutes: Optional[float] = None, history_size: int = 100):
        if window_minutes is not None:
            self.window_seconds = window_minutes * 60.0
        else:
            self.window_seconds = window_seconds
        self.history_size = history_size
        # topic -> deque of timestamps
        self.topic_events: Dict[str, deque] = defaultdict(deque)
        # topic -> list of historical velocity observations
        self.velocity_history: Dict[str, List[float]] = defaultdict(lambda: [1.0, 1.2, 0.8, 1.1, 0.9])

    def record_observation(self, topic_label: str, timestamp: float = None, count: int = 1):
        if timestamp is None:
            timestamp = time.time()
        for _ in range(max(1, int(count))):
            self.record_topic_event(topic_label, timestamp=timestamp)

    def record_topic_event(self, topic_label: str, timestamp: float = None):
        if timestamp is None:
            timestamp = time.time()
        self.topic_events[topic_label].append(timestamp)

        # Evict events older than 4 * window_seconds
        cutoff = timestamp - (4 * self.window_seconds)
        while self.topic_events[topic_label] and self.topic_events[topic_label][0] < cutoff:
            self.topic_events[topic_label].popleft()

    def calculate_velocity(self, topic_label: str, current_time: float = None) -> TopicVelocityResult:
        res = self.calculate_topic_velocity(topic_label, current_time=current_time)
        return TopicVelocityResult(
            topic_name=res["topic"],
            velocity=res["velocity_per_min"],
            z_score=res["z_score"],
            is_anomaly=res["is_anomaly"],
            current_count=res["current_window_count"],
            prior_count=res["prior_window_count"],
            baseline_mean=res["baseline_mean"],
            baseline_sigma=res["baseline_sigma"],
            status=res["status"]
        )

    def calculate_topic_velocity(self, topic_label: str, current_time: float = None) -> Dict[str, Any]:
        """
        Calculates current velocity (dTopic/dt) in events per minute,
        historical mean and sigma, and evaluates whether a 3.0 sigma spike exists.
        """
        if current_time is None:
            current_time = time.time()

        events = self.topic_events[topic_label]
        t_current_start = current_time - self.window_seconds
        t_previous_start = current_time - (2 * self.window_seconds)

        # Count events in current window [t - Delta t, t]
        current_count = sum(1 for ts in events if ts >= t_current_start)
        # Count events in prior window [t - 2Delta t, t - Delta t]
        prior_count = sum(1 for ts in events if t_previous_start <= ts < t_current_start)

        delta_minutes = self.window_seconds / 60.0
        # Velocity in mentions per minute
        velocity = max(0.0, round((current_count - prior_count) / delta_minutes, 2))

        # Retrieve historical baseline
        hist = self.velocity_history[topic_label]
        
        # Calculate baseline mean and sigma from history BEFORE appending the new observation
        mean = sum(hist) / len(hist) if hist else 1.0
        variance = sum((x - mean) ** 2 for x in hist) / len(hist) if hist else 0.25
        sigma = math.sqrt(variance) if variance > 0 else 0.5

        # Calculate Z-score against historical baseline
        z_score = round((velocity - mean) / sigma, 2) if sigma > 0 else 0.0
        is_anomaly = z_score >= 3.0 or (velocity > 5.0 and prior_count == 0)

        # Update historical velocity moving window after evaluation
        hist.append(velocity)
        if len(hist) > self.history_size:
            hist.pop(0)

        return {
            "topic": topic_label,
            "velocity_per_min": velocity,
            "current_window_count": current_count,
            "prior_window_count": prior_count,
            "baseline_mean": round(mean, 2),
            "baseline_sigma": round(sigma, 2),
            "z_score": z_score,
            "is_anomaly": is_anomaly,
            "status": "SPIKE ANOMALY (>3.0σ)" if is_anomaly else "NORMAL"
        }

    def get_all_velocities(self) -> List[Dict[str, Any]]:
        results = []
        now = time.time()
        for topic in list(self.topic_events.keys()):
            results.append(self.calculate_topic_velocity(topic, current_time=now))
        # Sort descending by velocity
        results.sort(key=lambda x: x["velocity_per_min"], reverse=True)
        return results

# Global singleton tracker
_global_velocity_tracker = TopicVelocityTracker()

def get_velocity_tracker() -> TopicVelocityTracker:
    return _global_velocity_tracker
