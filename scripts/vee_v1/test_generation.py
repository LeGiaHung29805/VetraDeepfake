"""Safety checks only. None of the mocked calls are included in quality tables."""

import json
import unittest
from unittest.mock import Mock, patch

from backend.app.vee.gemini import GENERATION, Measurement, ProviderError
from scripts.vee_v1.data import load_catalog
from scripts.vee_v1.generate import candidate_ids, choose


class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.catalog = load_catalog()
        self.provider = Mock()
        self.bill = Measurement(GENERATION, 120, 220, 11, 0, 0.0001)
        self.scores = {"high": 0.81, "low": 0.48, "score": 0.55}
        self.order = candidate_ids(self.scores, "example")
        self.text = "Điểm P1 cao hiểu như thế nào?"

    def pick(self):
        return choose(
            self.provider, self.catalog, "example", self.text, self.scores, (0.66, 0.01)
        )

    def reply(self, key):
        self.provider.generate.return_value = (
            json.dumps({"choice": 1 + self.order.index(key)}),
            self.bill,
        )

    def test_only_numbered_context(self):
        self.reply("high")
        self.assertEqual(self.pick()["selected"], "high")
        prompt = self.provider.generate.call_args.args[1]
        self.assertEqual(set(prompt), {"question", "options"})
        self.assertEqual(len(prompt["options"]), 3)
        for item in prompt["options"]:
            self.assertEqual(set(item), {"number", "passage"})
            self.assertNotIn("http", item["passage"])

    def test_fail_closed(self):
        self.reply("low")
        self.assertEqual(self.pick()["reason"], "DISAGREE")
        for payload in (
            '{"choice":0}',
            '{"choice":-1}',
            '{"choice":2,"claim":"other"}',
            None,
        ):
            self.provider.generate.return_value = (payload, self.bill)
            self.assertIsNone(self.pick()["selected"])

    def test_no_raw_provider_error(self):
        self.provider.generate.side_effect = ProviderError("HTTP_503")
        reply = self.pick()
        self.assertIsNone(reply["selected"])
        self.assertEqual(reply["reason"], "HTTP_503")
        self.provider.generate.assert_called_once()

    def test_disabled_before_egress(self):
        with patch("scripts.vee_v1.generate.denied", return_value={"TECH"}):
            self.assertEqual(self.pick()["reason"], "SOURCE_BLOCKED")
        self.scores["high"] = 0.60
        self.assertEqual(self.pick()["reason"], "NO_CONFIDENT_MATCH")
        self.provider.generate.assert_not_called()

    def test_withdrawn_after_send(self):
        self.reply("high")
        with patch(
            "scripts.vee_v1.generate.denied", side_effect=[set(), set(), set(), {"VEE"}]
        ):
            self.assertEqual(self.pick()["reason"], "REVOKED")

    def test_strict_deadline(self):
        self.reply("high")
        with patch(
            "scripts.vee_v1.generate.time.perf_counter_ns",
            side_effect=[0, 3_000_000_000, 3_000_000_001],
        ):
            row = self.pick()
            self.assertEqual(row["reason"], "LATE")
            self.assertIsNone(row["selected"])
            self.assertEqual(row["paid_input"], 220)
