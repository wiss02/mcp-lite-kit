import sys
from pathlib import Path as _Path
sys.path.insert(0, str(_Path(__file__).resolve().parent.parent / "src"))

import io
import json
import unittest
from mcp_lite_kit.builtin_tools import build_dev_tools_server


class ProtocolTests(unittest.TestCase):
    def test_invalid_envelopes_and_notifications(self):
        server = build_dev_tools_server()
        for req in ([], None, {"jsonrpc": "2.0", "method": 123}):
            self.assertEqual(server.handle_request(req)["error"]["code"], -32600)
        self.assertIsNone(server.handle_request({"jsonrpc": "2.0", "method": "unknown"}))
        req = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": [], "arguments": []}}
        self.assertEqual(server.handle_request(req)["error"]["code"], -32602)

    def test_stream_recovers_after_invalid_input(self):
        stream = io.StringIO("null\n{bad\n" + json.dumps({"jsonrpc": "2.0", "id": 2, "method": "ping"}) + "\n")
        output = io.StringIO()
        build_dev_tools_server().serve_stdio(stream, output)
        replies = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual([x.get("error", {}).get("code") for x in replies], [-32600, -32700, None])
        self.assertEqual(replies[-1]["id"], 2)
