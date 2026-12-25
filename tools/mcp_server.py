#!/usr/bin/env python3
"""Minimal MCP server (stdio, JSON-RPC 2.0) exposing the strategy gate check.

No dependencies. Run:  python3 tools/mcp_server.py
Tool: check_vwap_reversion_gate(stretch_pct | close+vwap, adx, rsi[, thresholds])
Returns the same verdict dict as gate_check.check_gate, as JSON text content.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate_check import check_gate, stretch_from_prices  # noqa: E402

TOOL = {
    "name": "check_vwap_reversion_gate",
    "description": ("Check the entry gate of the BYTEX VWAP mean-reversion strategy "
                    "(agungvg-vwap-reversion): stretched > deviation_pct below VWAP, "
                    "ADX < adx_max (ranging), RSI < rsi_max (oversold). "
                    "Returns BUY / NO_TRADE with per-condition pass/fail."),
    "inputSchema": {
        "type": "object",
        "properties": {
            "stretch_pct": {"type": "number", "description": "Percent the close is below VWAP"},
            "close": {"type": "number", "description": "Bar close (with vwap, instead of stretch_pct)"},
            "vwap": {"type": "number", "description": "Daily VWAP (with close)"},
            "adx": {"type": "number", "description": "ADX(14) reading"},
            "rsi": {"type": "number", "description": "RSI(14) reading"},
            "deviation_pct": {"type": "number", "default": 0.35},
            "adx_max": {"type": "number", "default": 25},
            "rsi_max": {"type": "number", "default": 35},
        },
        "required": ["adx", "rsi"],
    },
}


def call_tool(args):
    if args.get("stretch_pct") is not None:
        stretch = float(args["stretch_pct"])
    elif args.get("close") is not None and args.get("vwap") is not None:
        stretch = stretch_from_prices(float(args["close"]), float(args["vwap"]))
    else:
        raise ValueError("give stretch_pct, or close and vwap")
    return check_gate(stretch, float(args["adx"]), float(args["rsi"]),
                      float(args.get("deviation_pct", 0.35)),
                      float(args.get("adx_max", 25)),
                      float(args.get("rsi_max", 35)))


def handle(msg):
    method, mid = msg.get("method"), msg.get("id")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "bytex-vwap-reversion-gate", "version": "1.0.0"}}}
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": [TOOL]}}
    if method == "tools/call":
        params = msg.get("params") or {}
        if params.get("name") != TOOL["name"]:
            return {"jsonrpc": "2.0", "id": mid,
                    "error": {"code": -32602, "message": f"unknown tool {params.get('name')}"}}
        try:
            verdict = call_tool(params.get("arguments") or {})
            return {"jsonrpc": "2.0", "id": mid, "result": {
                "content": [{"type": "text", "text": json.dumps(verdict, indent=2)}],
                "isError": False}}
        except (ValueError, TypeError, KeyError) as exc:
            return {"jsonrpc": "2.0", "id": mid, "result": {
                "content": [{"type": "text", "text": f"error: {exc}"}], "isError": True}}
    if mid is None:
        return None
    return {"jsonrpc": "2.0", "id": mid,
            "error": {"code": -32601, "message": f"method not found: {method}"}}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            response = handle(json.loads(line))
        except json.JSONDecodeError as exc:
            response = {"jsonrpc": "2.0", "id": None,
                        "error": {"code": -32700, "message": str(exc)}}
        if response is not None:
            print(json.dumps(response), flush=True)


if __name__ == "__main__":
    main()
