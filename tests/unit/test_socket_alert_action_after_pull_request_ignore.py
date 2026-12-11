import json
import unittest
from dataclasses import asdict
from unittest.mock import Mock, patch

from socketdev import socketdev
from socketdev.fullscans import DiffArtifacts, SocketAlert, StreamDiffResponse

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


def _commit(scan_id):
    return {"repository_id": "repo-1", "branch": "main", "id": scan_id,
            "organization_id": "org-1", "committers": []}


class TestStreamDiffCarriesActionAfterPullRequestIgnore(unittest.TestCase):
    def test_typed_stream_diff_keeps_the_field(self):
        response = Mock(status_code=200, headers={"content-type": "application/json"})
        response.json.return_value = {
            "before": _commit("scan-before"),
            "after": _commit("scan-after"),
            "diff_report_url": "https://socket.dev/diff",
            "artifacts": DIFF_SCAN_ARTIFACTS,
        }
        with patch("socketdev.core.api.requests") as requests:
            requests.request.return_value = response
            result = socketdev(token="test-token").fullscans.stream_diff(
                "org", "scan-before", "scan-after", use_types=True
            )

        self.assertIsInstance(result, StreamDiffResponse)
        alerts = {alert.key: alert for alert in result.data.artifacts.added[0].alerts}
        self.assertEqual(alerts["key-kept"].actionAfterPullRequestIgnore, "error")
        self.assertEqual(alerts["key-lowered"].actionAfterPullRequestIgnore, "warn")
        self.assertIsNone(alerts["key-removed"].actionAfterPullRequestIgnore)


if __name__ == "__main__":
    unittest.main()
