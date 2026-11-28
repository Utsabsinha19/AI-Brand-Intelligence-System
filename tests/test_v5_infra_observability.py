import unittest
import asyncio
import os
import sys
import json
import yaml

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi.testclient import TestClient
from backend.api.main import app
from backend.metrics.exporter import (
    record_ingest_event,
    record_nlp_latency,
    set_queue_lag,
    increment_ws_connections,
    decrement_ws_connections,
    record_dlq_event,
    get_metrics_text,
    PROMETHEUS_AVAILABLE
)
from backend.stream.dlq import get_dead_letter_queue
from scripts.replay_dlq import replay_dead_letter_queue

class TestV5InfraObservability(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)

    def test_01_prometheus_metrics_instruments(self):
        """Test recording of all core BrandSynapse Prometheus metrics."""
        # 1. Ingest counter
        record_ingest_event(tenant_id="test_tenant_a", source="zendesk")
        record_ingest_event(tenant_id="test_tenant_a", source="zendesk")
        record_ingest_event(tenant_id="test_tenant_b", source="shopify")

        # 2. NLP Latency histogram
        record_nlp_latency(0.045, model_tier="roberta_v2", sentiment_label="Positive")
        record_nlp_latency(0.120, model_tier="roberta_v2", sentiment_label="Negative")

        # 3. Queue lag gauge
        set_queue_lag("stream:feedback:raw", 142)

        # 4. WebSocket connection tracking
        increment_ws_connections("test_tenant_a")
        increment_ws_connections("test_tenant_a")
        decrement_ws_connections("test_tenant_a")

        # 5. DLQ counter
        record_dlq_event(reason="clickhouse_timeout")

        # 6. Verify formatted output text
        metrics_text = get_metrics_text()
        self.assertIsInstance(metrics_text, str)
        self.assertIn("brandsynapse_ingest_events_total", metrics_text)
        self.assertIn("brandsynapse_nlp_latency_seconds", metrics_text)
        self.assertIn("brandsynapse_queue_lag_messages", metrics_text)
        self.assertIn("brandsynapse_active_websocket_connections", metrics_text)
        self.assertIn("brandsynapse_dlq_events_total", metrics_text)

    def test_02_fastapi_metrics_and_health_endpoints(self):
        """Test GET /metrics and GET /healthz endpoints on FastAPI."""
        # Test /healthz
        res_health = self.client.get("/healthz")
        self.assertEqual(res_health.status_code, 200)
        data = res_health.json()
        self.assertIn(data.get("status"), ["healthy", "ok"])
        self.assertIn(data.get("version"), ["5.0.0-GA", "6.0.0-DISRUPTIVE", "7.0.0-SWARM", "9.0.0-FRONTIER", "10.0.0-FLAGSHIP"])

        # Test /metrics
        res_metrics = self.client.get("/metrics")
        self.assertEqual(res_metrics.status_code, 200)
        self.assertIn("text/plain", res_metrics.headers.get("content-type", ""))
        self.assertIn("brandsynapse_ingest_events_total", res_metrics.text)

    def test_03_dlq_replay_runbook_utility(self):
        """Test Dead Letter Queue quarantine inspection and automated replay."""
        dlq = get_dead_letter_queue()
        dlq.clear_dlq()

        # Seed 3 items into DLQ
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        for i in range(3):
            loop.run_until_complete(dlq.push_dlq(
                raw_payload={"raw_text": f"Simulated DLQ recovery message {i+1}", "tenant_id": "tenant_sre_01"},
                error_reason="SimulatedClickHouseOutage",
                tenant_id="tenant_sre_01",
                source="unit_test"
            ))

        depth_before = loop.run_until_complete(dlq.get_depth())
        self.assertEqual(depth_before, 3)

        # 1. Dry Run test
        dry_result = loop.run_until_complete(replay_dead_letter_queue(
            stream="stream:dlq.clickhouse",
            limit=10,
            dry_run=True,
            purge_after=True
        ))
        self.assertTrue(dry_result.get("dry_run"))
        self.assertEqual(dry_result.get("total_found"), 3)
        self.assertEqual(dry_result.get("replayed"), 0)
        # Verify messages NOT purged during dry run
        self.assertEqual(loop.run_until_complete(dlq.get_depth()), 3)

        # 2. Live Replay test
        live_result = loop.run_until_complete(replay_dead_letter_queue(
            stream="stream:dlq.clickhouse",
            limit=10,
            dry_run=False,
            purge_after=True
        ))
        self.assertFalse(live_result.get("dry_run"))
        self.assertEqual(live_result.get("replayed"), 3)
        self.assertEqual(live_result.get("failed"), 0)

        # Verify messages purged after successful replay
        depth_after = loop.run_until_complete(dlq.get_depth())
        self.assertEqual(depth_after, 0)

    def test_04_terraform_iac_manifests(self):
        """Verify Terraform configuration files are present and contain required resource specs."""
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'terraform'))
        main_tf = os.path.join(base_dir, 'main.tf')
        var_tf = os.path.join(base_dir, 'variables.tf')
        out_tf = os.path.join(base_dir, 'outputs.tf')

        self.assertTrue(os.path.exists(main_tf), "terraform/main.tf must exist")
        self.assertTrue(os.path.exists(var_tf), "terraform/variables.tf must exist")
        self.assertTrue(os.path.exists(out_tf), "terraform/outputs.tf must exist")

        with open(main_tf, 'r', encoding='utf-8') as f:
            content = f.read()
            self.assertIn("c6i.2xlarge", content)
            self.assertIn("aws_msk_cluster", content)
            self.assertIn("aws_elasticache_replication_group", content)
            self.assertIn("aws_kms_key", content)

        with open(var_tf, 'r', encoding='utf-8') as f:
            var_content = f.read()
            self.assertIn("brandsynapse-prod-eks", var_content)

    def test_05_kubernetes_manifests(self):
        """Verify Kubernetes manifests for consumer worker, API gateway, and configs exist and have required resources."""
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'k8s'))
        worker_k8s = os.path.join(base_dir, 'consumer-worker.yaml')
        gateway_k8s = os.path.join(base_dir, 'api-gateway.yaml')
        config_k8s = os.path.join(base_dir, 'configmap-secrets.yaml')

        self.assertTrue(os.path.exists(worker_k8s), "k8s/consumer-worker.yaml must exist")
        self.assertTrue(os.path.exists(gateway_k8s), "k8s/api-gateway.yaml must exist")
        self.assertTrue(os.path.exists(config_k8s), "k8s/configmap-secrets.yaml must exist")

        # Validate worker deployment and HPA
        with open(worker_k8s, 'r', encoding='utf-8') as f:
            docs = list(yaml.safe_load_all(f))
            kinds = [d.get('kind') for d in docs if d]
            self.assertIn('Deployment', kinds)
            self.assertIn('HorizontalPodAutoscaler', kinds)

        # Validate gateway deployment, service, ingress, PDB
        with open(gateway_k8s, 'r', encoding='utf-8') as f:
            docs = list(yaml.safe_load_all(f))
            kinds = [d.get('kind') for d in docs if d]
            self.assertIn('Deployment', kinds)
            self.assertIn('Service', kinds)
            self.assertIn('Ingress', kinds)
            self.assertIn('PodDisruptionBudget', kinds)

    def test_06_observability_alerts_and_dashboards(self):
        """Verify Prometheus alerting rules and Grafana JSON dashboard specifications."""
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'monitoring'))
        alerts_yaml = os.path.join(base_dir, 'prometheus-alerts.yaml')
        grafana_json = os.path.join(base_dir, 'grafana-dashboard.json')

        self.assertTrue(os.path.exists(alerts_yaml), "monitoring/prometheus-alerts.yaml must exist")
        self.assertTrue(os.path.exists(grafana_json), "monitoring/grafana-dashboard.json must exist")

        with open(alerts_yaml, 'r', encoding='utf-8') as f:
            doc = yaml.safe_load(f)
            self.assertEqual(doc.get('kind'), 'PrometheusRule')
            rules = doc['spec']['groups'][0]['rules']
            alert_names = [r.get('alert') for r in rules]
            self.assertIn('BrandsynapseHighQueueLag', alert_names)
            self.assertIn('BrandsynapseHighNlpLatency', alert_names)
            self.assertIn('BrandsynapseClickHouseIngestionOutage', alert_names)

        with open(grafana_json, 'r', encoding='utf-8') as f:
            dash = json.load(f)
            self.assertEqual(dash.get('uid'), 'brandsynapse-sre-overview')
            panels = dash.get('panels', [])
            self.assertGreaterEqual(len(panels), 5)

    def test_07_github_actions_ci_cd_workflow(self):
        """Verify GitHub Actions production deployment workflow."""
        wf_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '.github', 'workflows', 'deploy-prod.yml'))
        self.assertTrue(os.path.exists(wf_path), ".github/workflows/deploy-prod.yml must exist")

        with open(wf_path, 'r', encoding='utf-8') as f:
            wf = yaml.safe_load(f)
            self.assertIn('jobs', wf)
            self.assertIn('security-and-lint', wf['jobs'])
            self.assertIn('build-and-push', wf['jobs'])
            self.assertIn('deploy-eks', wf['jobs'])

if __name__ == '__main__':
    unittest.main()
