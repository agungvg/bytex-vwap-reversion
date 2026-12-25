#!/usr/bin/env python3
"""Tests: python3 -m unittest discover -s tools -v   (or run this file)"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate_check import check_gate, stretch_from_prices  # noqa: E402
import mcp_server  # noqa: E402

HERE = Path(__file__).resolve().parent


class GateLogic(unittest.TestCase):
    def test_buy_when_all_three_hold(self):
        r = check_gate(0.42, 18, 29)
        self.assertEqual(r["verdict"], "BUY")
        self.assertEqual(r["failed"], [])
        self.assertTrue(all(c["pass"] for c in r["conditions"]))

    def test_trending_market_closes_gate(self):
        r = check_gate(0.42, 31, 29)
        self.assertEqual(r["verdict"], "NO_TRADE")
        self.assertEqual(r["failed"], ["ranging"])

    def test_small_stretch_and_high_rsi_fail(self):
        r = check_gate(0.20, 18, 44)
        self.assertEqual(r["failed"], ["stretched", "oversold"])

    def test_boundaries_match_strategy_document(self):
        # strategy.json: stretched gt deviationPct, adx lt adxMax, rsi lt rsiMax
        self.assertEqual(check_gate(0.35, 25, 35)["failed"],
                         ["stretched", "ranging", "oversold"])
        self.assertEqual(check_gate(0.3501, 24.99, 34.99)["verdict"], "BUY")

    def test_custom_thresholds(self):
        self.assertEqual(check_gate(0.20, 18, 29, deviation_pct=0.15)["verdict"], "BUY")

    def test_stretch_from_prices(self):
        self.assertAlmostEqual(stretch_from_prices(49800, 50000), 0.4)
        self.assertAlmostEqual(stretch_from_prices(50100, 50000), -0.2)

    def test_bad_readings_rejected(self):
        with self.assertRaises(ValueError):
            check_gate(0.42, 101, 29)
        with self.assertRaises(ValueError):
            check_gate(0.42, 18, -1)
        with self.assertRaises(ValueError):
            stretch_from_prices(49800, 0)


class Cli(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(HERE / "gate_check.py"), *args],
                              capture_output=True, text=True)

    def test_cli_buy_exit_0(self):
        p = self.run_cli("--stretch", "0.42", "--adx", "18", "--rsi", "29")
        self.assertEqual(p.returncode, 0)
        self.assertIn("BUY", p.stdout)

    def test_cli_no_trade_exit_1_json(self):
        p = self.run_cli("--close", "49800", "--vwap", "50000",
                         "--adx", "31", "--rsi", "29", "--json")
        self.assertEqual(p.returncode, 1)
        self.assertEqual(json.loads(p.stdout)["failed"], ["ranging"])


class Mcp(unittest.TestCase):
    def test_initialize_and_list(self):
        init = mcp_server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init["result"]["serverInfo"]["name"], "bytex-vwap-reversion-gate")
        tools = mcp_server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        self.assertEqual(tools["result"]["tools"][0]["name"], "check_vwap_reversion_gate")

    def test_call_buy_and_no_trade(self):
        for args, verdict in (({"stretch_pct": 0.42, "adx": 18, "rsi": 29}, "BUY"),
                              ({"close": 49800, "vwap": 50000, "adx": 40, "rsi": 29}, "NO_TRADE")):
            resp = mcp_server.handle({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                                      "params": {"name": "check_vwap_reversion_gate",
                                                 "arguments": args}})
            self.assertFalse(resp["result"]["isError"])
            self.assertEqual(json.loads(resp["result"]["content"][0]["text"])["verdict"], verdict)

    def test_call_bad_input_is_error_not_crash(self):
        resp = mcp_server.handle({"jsonrpc": "2.0", "id": 4, "method": "tools/call",
                                  "params": {"name": "check_vwap_reversion_gate",
                                             "arguments": {"adx": 18, "rsi": 29}}})
        self.assertTrue(resp["result"]["isError"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
