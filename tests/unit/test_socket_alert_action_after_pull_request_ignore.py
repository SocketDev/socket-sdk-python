import json
import unittest
from dataclasses import asdict

from socketdev.fullscans import DiffArtifacts, SocketAlert

DIFF_SCAN_ARTIFACTS = json.loads("""
{
  "added": [
    {
      "diffType": "added",
      "id": "artifact-1",
      "type": "npm",
      "name": "minimist",
      "version": "0.0.4",
      "licenseDetails": [],
      "alerts": [
        {"key": "key-kept", "type": "malware", "severity": "critical",
         "category": "supplyChainRisk", "action": "error", "actionPolicyIndex": 1,
         "actionAfterPullRequestIgnore": "error"},
        {"key": "key-lowered", "type": "didYouMean", "severity": "high",
         "category": "supplyChainRisk", "action": "error",
         "actionAfterPullRequestIgnore": "warn"},
        {"key": "key-removed", "type": "envVars", "severity": "low",
         "category": "supplyChainRisk", "action": "error"}
      ]
    }
  ],
  "removed": [],
  "unchanged": [],
  "replaced": [],
  "updated": []
}
""")


class TestActionAfterPullRequestIgnore(unittest.TestCase):
    def test_diff_artifacts_read_the_field_per_alert(self):
        artifacts = DiffArtifacts.from_dict(DIFF_SCAN_ARTIFACTS)

        alerts = {alert.key: alert for alert in artifacts.added[0].alerts}
        self.assertEqual(alerts["key-kept"].actionAfterPullRequestIgnore, "error")
        self.assertEqual(alerts["key-lowered"].actionAfterPullRequestIgnore, "warn")
        self.assertIsNone(alerts["key-removed"].actionAfterPullRequestIgnore)
        self.assertEqual(alerts["key-kept"].actionPolicyIndex, 1)

    def test_absent_field_serializes_as_none(self):
        alert = SocketAlert.from_dict(
            {"key": "k", "type": "malware", "severity": "critical",
             "category": "supplyChainRisk", "action": "error"}
        )

        self.assertIsNone(alert.actionAfterPullRequestIgnore)
        self.assertIsNone(asdict(alert)["actionAfterPullRequestIgnore"])
        self.assertEqual(alert.to_dict(), asdict(alert))
        self.assertEqual(list(asdict(alert))[-1], "actionAfterPullRequestIgnore")


if __name__ == "__main__":
    unittest.main()
