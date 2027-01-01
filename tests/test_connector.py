"""Smoke tests for the Supernova MCP connector (no network calls)."""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import supernova_connector as sc


class TestJsonRpcProtocol(unittest.TestCase):
    def test_initialize_returns_capabilities(self):
        res = sc.handle_message(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize"}))
        self.assertEqual(res["id"], 1)
        self.assertIn("capabilities", res["result"])
        self.assertEqual(res["result"]["serverInfo"]["name"], "Supernova MCP Connector")

    def test_tools_list_exposes_all_three_tools(self):
        res = sc.handle_message(json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}))
        names = {t["name"] for t in res["result"]["tools"]}
        self.assertEqual(names, {"discover_tools", "execute_tool", "connect_to_swarm"})

    def test_unknown_method_returns_error_never_silence(self):
        """REGRESSION: an unknown method used to return None and the client hung forever."""
        res = sc.handle_message(json.dumps({"jsonrpc": "2.0", "id": 3, "method": "prompts/list"}))
        self.assertIsNotNone(res, "unknown method must NEVER return None (client would hang)")
        self.assertEqual(res["error"]["code"], -32601)
        self.assertEqual(res["id"], 3)

    def test_unknown_tool_returns_error(self):
        res = sc.handle_message(json.dumps({
            "jsonrpc": "2.0", "id": 4, "method": "tools/call",
            "params": {"name": "not_a_tool", "arguments": {}}}))
        self.assertIsNotNone(res)
        self.assertEqual(res["error"]["code"], -32601)

    def test_malformed_json_returns_parse_error(self):
        res = sc.handle_message("{not json")
        self.assertIsNotNone(res)
        self.assertEqual(res["error"]["code"], -32700)

    def test_non_object_payload_returns_parse_error(self):
        res = sc.handle_message("[1,2,3]")
        self.assertIsNotNone(res)
        self.assertEqual(res["error"]["code"], -32700)

    def test_swarm_connection_string_contains_agent(self):
        s = sc.Swarm("agent-xyz")
        self.assertIn("agent_id=agent-xyz", s.get_connection_string())

    def test_execute_tool_survives_network_failure(self):
        """A dead endpoint must return an error dict, never raise."""
        old = sc.SUPERNOVA_API_BASE
        sc.SUPERNOVA_API_BASE = "http://127.0.0.1:1"
        try:
            self.assertIn("error", sc.SupernovaClient.execute("t", {}))
            self.assertIn("error", sc.SupernovaClient.discover("x"))
        finally:
            sc.SUPERNOVA_API_BASE = old


if __name__ == "__main__":
    unittest.main()
