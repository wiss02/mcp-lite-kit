import os
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from mcp_lite_kit.builtin_tools import build_dev_tools_server, build_notes_server  # noqa: E402
from mcp_lite_kit.validator import scaffold_server, validate_stdio_server  # noqa: E402


class TestMcpLiteKit(unittest.TestCase):
    def test_dev_tools_direct_requests(self) -> None:
        srv = build_dev_tools_server()
        init = srv.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init["result"]["serverInfo"]["name"], "mcp-lite-dev-tools")

        call = srv.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": "hash_text", "arguments": {"text": "hello", "algorithm": "sha256"}},
            }
        )
        self.assertFalse(call["result"]["isError"])
        self.assertEqual(len(call["result"]["content"][0]["text"]), 64)

    def test_notes_server_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            srv = build_notes_server(Path(tmp) / "notes.json")
            add = srv.handle_request(
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {"name": "add_note", "arguments": {"title": "MCP", "body": "Works offline"}},
                }
            )
            self.assertFalse(add["result"]["isError"])
            search = srv.handle_request(
                {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {"name": "search_notes", "arguments": {"query": "offline"}},
                }
            )
            self.assertIn("Works offline", search["result"]["content"][0]["text"])

    def test_subprocess_stdio_validator_end_to_end(self) -> None:
        env = dict(os.environ)
        env["PYTHONPATH"] = str(REPO_ROOT / "src")
        old_pp = os.environ.get("PYTHONPATH")
        os.environ["PYTHONPATH"] = str(REPO_ROOT / "src")
        try:
            report = validate_stdio_server([sys.executable, "-m", "mcp_lite_kit", "serve", "--preset", "dev-tools"])
        finally:
            if old_pp is None:
                os.environ.pop("PYTHONPATH", None)
            else:
                os.environ["PYTHONPATH"] = old_pp

        self.assertTrue(report.ok, f"Validation failed: {report.errors}")
        self.assertEqual(report.server_name, "mcp-lite-dev-tools")
        self.assertIn("format_json", report.tools)
        self.assertIn("hash_text", report.tools)

    def test_scaffold_server(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = scaffold_server("demo-tools", Path(tmp))
            self.assertTrue(out.is_file())
            self.assertIn("McpServer", out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
