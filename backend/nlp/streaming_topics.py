from typing import Tuple, List

TOPIC_CLUSTERS = [
    (1, "Shipping, Courier & Delivery Experience", ["delivery", "shipping", "courier", "package", "arrive", "late", "transit", "lost"]),
    (2, "Hardware Reliability & Battery Performance", ["battery", "drain", "heat", "charge", "screen", "camera", "hardware", "durability"]),
    (3, "Customer Support & Response Turnaround", ["support", "agent", "service", "help", "ticket", "rude", "rep", "call"]),
    (4, "Billing, Pricing & Subscription Refunds", ["refund", "price", "charged", "billing", "cost", "subscription", "money", "overpriced"]),
    (5, "Mobile App & Digital Checkout Usability", ["app", "website", "checkout", "bug", "crash", "login", "glitch", "update"])
]

class StreamingTopicEngine:
    """
    Real-Time Online Topic Assignment Engine.
    Maps incoming stream items to dynamic topic clusters with sub-millisecond execution.
    """
    def assign_topic(self, cleaned_text: str) -> Tuple[int, str]:
        words = set(cleaned_text.lower().split())
        best_topic_id = 0
        best_topic_label = "General Consumer Feedback"
        max_matches = 0

        for topic_id, label, keywords in TOPIC_CLUSTERS:
            matches = len(words.intersection(keywords))
            if matches > max_matches:
                max_matches = matches
                best_topic_id = topic_id
                best_topic_label = label

        return best_topic_id, best_topic_label
