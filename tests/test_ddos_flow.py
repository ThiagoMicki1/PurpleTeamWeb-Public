"""Exercise DDoS parsing, model identity, and the disposable proxy gate."""

import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "lab" / "protection"), str(ROOT / "lab" / "ddos_flow")]

import ddos_flow
import proxy


SUMMARY = {
    "packets_per_second": 100.0, "bytes_per_second": 50000.0,
    "flows_per_window": 20, "distinct_source_count_bucket": 3,
    "syn_fraction": 0.2, "udp_fraction": 0.1, "icmp_fraction": 0.0,
    "mean_flow_duration_ms": 400.0, "bytes_per_packet": 100.0,
}


class DdosFlowTests(unittest.TestCase):
    def test_feature_projection_rejects_extra_and_out_of_range_fields(self):
        self.assertEqual(ddos_flow.project(SUMMARY).shape, (len(ddos_flow.FEATURES),))
        with self.assertRaises(ValueError):
            ddos_flow.project({**SUMMARY, "source_ip": "192.0.2.1"})
        with self.assertRaises(ValueError):
            ddos_flow.project({**SUMMARY, "flows_per_window": 20.5})

    def test_catalog_model_scores_only_the_hand_authored_benign_control(self):
        model = ddos_flow.FrozenDdosModel(ROOT / "catalog" / "models" / "flow" / "ddos-attempt-02")
        result = model.score(SUMMARY)
        self.assertFalse(result["alert"])
        self.assertEqual(result["model_version"], "pt-ddos-flow-logreg-synthetic-v1")
        self.assertEqual(len(result["model_sha256"]), 64)

    def test_gate_fails_open_for_monitor_mode_outage_and_expiry(self):
        now = datetime.now(timezone.utc)
        self.assertEqual(proxy.gate_decision("GET", proxy.TARGET, None, None, True, now)[0], False)
        self.assertEqual(proxy.gate_decision("GET", proxy.TARGET, {}, None, False, now)[0], False)
        with tempfile.TemporaryDirectory() as directory:
            config = {"model_cutoff": 0.8}
            config_path = Path(directory) / "config.json"
            config_path.write_text(json.dumps(config), encoding="utf-8")
            import hashlib
            config_sha = hashlib.sha256(config_path.read_bytes()).hexdigest()
            model_sha = "a" * 64
            entry = {"model_version": "synthetic-test-model", "model_sha256": model_sha,
                     "config_sha256": config_sha}
            gate = {"mode": "active", "approval_id": "fixture-approval",
                    "service_id": proxy.SERVICE_ID, "route": proxy.TARGET, "method": "GET",
                    "model_sha256": model_sha, "config_sha256": config_sha,
                    "threshold": 0.8, "expiry_seconds": 600,
                    "expires_at": (now + timedelta(minutes=1)).isoformat()}
            latest = {"service_id": proxy.SERVICE_ID, "route": proxy.TARGET,
                      "model_version": "synthetic-test-model", "model_sha256": model_sha,
                      "config_sha256": config_sha, "threshold": 0.8,
                      "decision": "alert", "timestamp": now.isoformat()}
            with (patch.object(proxy, "FROZEN", Path(directory)),
                  patch.object(proxy, "APPROVAL_ID", "fixture-approval"),
                  patch.object(proxy, "APPROVED_CONFIG_SHA256", config_sha),
                  patch.object(proxy, "runtime_entry", return_value=entry)):
                self.assertEqual(proxy.gate_decision("GET", proxy.TARGET, gate, latest, True, now)[0], True)
                expired = {**gate, "expires_at": (now - timedelta(seconds=1)).isoformat()}
                self.assertEqual(proxy.gate_decision("GET", proxy.TARGET, expired, latest, True, now)[0], False)
                mismatched = {**latest, "config_sha256": "f" * 64}
                self.assertEqual(proxy.gate_decision("GET", proxy.TARGET, gate, mismatched, True, now)[0], False)


if __name__ == "__main__":
    unittest.main()
