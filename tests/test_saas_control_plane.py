import os
import sys
import unittest

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi.testclient import TestClient
from backend.api.main import app


class TestSaaSControlPlane(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_saas_workspace_billing_and_keys(self):
        # 1. List plans & seeded workspaces
        plans = self.client.get("/api/v1/saas/plans")
        self.assertEqual(plans.status_code, 200)
        self.assertIn("enterprise", plans.json())

        ws_list = self.client.get("/api/v1/saas/workspaces")
        self.assertEqual(ws_list.status_code, 200)
        self.assertGreaterEqual(len(ws_list.json()), 3)

        # 2. Create a new tenant workspace
        created = self.client.post(
            "/api/v1/saas/workspaces",
            json={"name": "Portfolio Demo Corp", "owner_email": "utsab@brandsynapse.ai", "tier": "starter"},
        )
        self.assertEqual(created.status_code, 200)
        tenant_id = created.json()["tenant_id"]

        # 3. Login session token
        login = self.client.post(
            "/api/v1/saas/auth/login",
            json={"email": "utsab@brandsynapse.ai", "tenant_id": tenant_id},
        )
        self.assertEqual(login.status_code, 200)
        self.assertTrue(login.json()["access_token"].startswith("bs_sess_"))

        # 4. Meter event usage & upgrade tier
        metered = self.client.post(f"/api/v1/saas/workspaces/{tenant_id}/meter?count=5")
        self.assertEqual(metered.status_code, 200)
        self.assertEqual(metered.json()["events_used_month"], 5)

        upgraded = self.client.post(
            f"/api/v1/saas/workspaces/{tenant_id}/upgrade",
            json={"tier": "enterprise"},
        )
        self.assertEqual(upgraded.status_code, 200)
        self.assertEqual(upgraded.json()["tier"], "enterprise")
        self.assertEqual(upgraded.json()["rpm_limit"], 10000)

        # 5. Create & revoke scoped API key
        key_res = self.client.post(
            f"/api/v1/saas/workspaces/{tenant_id}/keys",
            json={"label": "Vercel Prod Key"},
        )
        self.assertEqual(key_res.status_code, 200)
        self.assertTrue(key_res.json()["plaintext_secret"].startswith("bs_live_"))
        key_id = key_res.json()["key"]["key_id"]

        revoked = self.client.delete(f"/api/v1/saas/workspaces/{tenant_id}/keys/{key_id}")
        self.assertEqual(revoked.status_code, 200)
        self.assertEqual(revoked.json()["status"], "revoked")


if __name__ == "__main__":
    unittest.main()
