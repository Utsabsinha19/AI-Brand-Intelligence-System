import math
import os
import sys
import unittest

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi.testclient import TestClient
from backend.api.main import app
from backend.agents.memory import _compute_text_embedding, cosine_similarity
from backend.nlp.hybrid_sentiment import HybridSentimentEngine


class TestMLRigor(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.engine = HybridSentimentEngine()

    def test_deterministic_blake2b_embeddings(self):
        v1 = _compute_text_embedding("Package arrived damaged and delayed")
        v2 = _compute_text_embedding("Package arrived damaged and delayed")
        v3 = _compute_text_embedding("Package arrived damage and delay")
        self.assertEqual(len(v1), 64)
        self.assertEqual(v1, v2)
        norm = math.sqrt(sum(x * x for x in v1))
        self.assertAlmostEqual(norm, 1.0, places=3)
        # Subword char 3-grams preserve high similarity across morphological variants
        self.assertGreater(cosine_similarity(v1, v3), 0.55)

    def test_adversative_clause_and_softmax_calibration(self):
        res = self.engine.analyze(
            "The UI is great, but billing double charged me and the service outage is unacceptable."
        )
        self.assertEqual(res.label, "Negative")
        self.assertLess(res.score, -0.05)
        prob_sum = sum(res.probabilities.values())
        self.assertAlmostEqual(prob_sum, 1.0, places=2)

    def test_ml_diagnostics_endpoint(self):
        self.engine.analyze("Seamless and phenomenal experience!")
        resp = self.client.get("/api/v1/metrics/ml-diagnostics")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertGreaterEqual(data["total_inferences"], 1)
        self.assertIn("latency_p95_ms", data)
        self.assertIn("drift_status", data)


if __name__ == "__main__":
    unittest.main()
