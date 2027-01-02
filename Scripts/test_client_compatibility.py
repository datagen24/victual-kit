"""Exercise normalization without fetching a moving server branch."""

import json
import runpy
import unittest
from pathlib import Path

SCRIPT = runpy.run_path(str(Path(__file__).with_name("update-openapi.py")))
adapt = SCRIPT["client_compatibility"]


class CompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.document = json.loads(SCRIPT["VENDORED"].read_bytes())

    def test_missing_errors_are_added_once(self):
        adapt(self.document)
        self.assertEqual(adapt(self.document), [])
        stock = self.document["paths"]["/stock"]["get"]["responses"]
        self.assertEqual(stock["400"]["content"]["application/json"]["schema"],
                         {"$ref": "#/components/schemas/ApiError"})
        unavailable = self.document["components"]["responses"]["SchemaUnavailable"]
        self.assertIn("text/plain", unavailable["content"])
        self.assertIn("application/json", unavailable["content"])

    def test_newer_responses_and_unrelated_requirements_survive(self):
        paths = self.document["paths"]
        info = paths["/system/info"]["get"]["responses"]
        info["400"] = {"$ref": "#/components/responses/MixedCredentials"}
        schema = info["200"]["content"]["application/json"]["schema"]
        schema["required"] = ["victual_version", "stock_booking_idempotency", "db_version", "client"]
        components = self.document["components"]
        capabilities = components["schemas"]["CurrentUserCapabilities"]
        capabilities["required"] = ["permissions", "scoped", "user_permissions"]
        unavailable = components["responses"]["SchemaUnavailable"]
        unavailable["content"]["application/json"] = {"schema": {"type": "object"}}

        adapt(self.document)

        self.assertEqual(info["400"], {"$ref": "#/components/responses/MixedCredentials"})
        self.assertEqual(unavailable["content"]["application/json"], {"schema": {"type": "object"}})
        self.assertNotIn("required", schema)
        self.assertEqual(capabilities["required"], ["permissions"])


if __name__ == "__main__":
    unittest.main()
