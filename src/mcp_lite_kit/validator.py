"""Automated subprocess MCP protocol validator and server scaffolder."""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List


@dataclass
class ValidationReport:
    ok: bool
    server_name: str = ""
    protocol_version: str = ""
    tools: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)


def validate_stdio_server(cmd: List[str], timeout_sec: float = 10.0) -> ValidationReport:
    """Spawn a stdio MCP server and verify initialize + ping + tools/list compliance."""
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    assert proc.stdin is not None and proc.stdout is not None

    requests = [
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "mcp-lite-validator", "version": "1.0.0"},
            },
        },
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "ping"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
    ]

    payload = "\n".join(json.dumps(r) for r in requests) + "\n"
    try:
        stdout, stderr = proc.communicate(payload, timeout=timeout_sec)
    except subprocess.TimeoutExpired:
        proc.kill()
        return ValidationReport(ok=False, errors=["Server timed out during MCP handshake"])

    lines = [ln.strip() for ln in stdout.splitlines() if ln.strip()]
    responses: Dict[int, dict] = {}
    errors: List[str] = []

    for ln in lines:
        try:
            msg = json.loads(ln)
            if "id" in msg and msg["id"] is not None:
                responses[msg["id"]] = msg
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON line from server: {exc}")

    server_name = ""
    protocol_version = ""
    tools: List[str] = []

    init_resp = responses.get(1)
    if not init_resp or "result" not in init_resp:
        errors.append(f"Missing/invalid initialize response (stderr={stderr.strip()})")
    else:
        res = init_resp["result"]
        protocol_version = str(res.get("protocolVersion", ""))
        server_name = str(res.get("serverInfo", {}).get("name", ""))
        if not protocol_version:
            errors.append("initialize result missing protocolVersion")

    if 2 not in responses or "result" not in responses[2]:
        errors.append("Missing/invalid ping response")

    tools_resp = responses.get(3)
    if not tools_resp or "result" not in tools_resp or "tools" not in tools_resp["result"]:
        errors.append("Missing/invalid tools/list response")
    else:
        for t in tools_resp["result"]["tools"]:
            if "name" not in t or "inputSchema" not in t:
                errors.append(f"Tool missing required fields: {t}")
            else:
                tools.append(t["name"])

    return ValidationReport(
        ok=len(errors) == 0,
        server_name=server_name,
        protocol_version=protocol_version,
        tools=tools,
        errors=errors,
    )


def scaffold_server(name: str, target_dir: Path) -> Path:
    """Create a standalone zero-dependency MCP server Python script."""
    out_dir = target_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    safe_file = f"{name.replace('-', '_')}_mcp.py"
    out_file = out_dir / safe_file

    template = f'''#!/usr/bin/env python3
"""Standalone MCP stdio server scaffolded by mcp-lite-kit."""

from mcp_lite_kit import McpServer, ToolDef


def main() -> None:
    server = McpServer("{name}", "1.0.0")
    server.register_tool(
        ToolDef(
            name="echo_upper",
            description="Return input text converted to uppercase.",
            input_schema={{
                "type": "object",
                "properties": {{"text": {{"type": "string"}}}},
                "required": ["text"],
            }},
            handler=lambda args: args.get("text", "").upper(),
        )
    )
    server.serve_stdio()


if __name__ == "__main__":
    main()
'''
    out_file.write_text(template, encoding="utf-8")
    return out_file
