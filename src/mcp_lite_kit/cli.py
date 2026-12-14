"""CLI for mcp-lite-kit."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import List, Optional

from . import __version__
from .builtin_tools import build_dev_tools_server, build_notes_server
from .validator import scaffold_server, validate_stdio_server


def cmd_serve(args: argparse.Namespace) -> int:
    if args.preset == "dev-tools":
        server = build_dev_tools_server()
    else:
        server = build_notes_server(Path(args.notes_file))
    server.serve_stdio()
    return 0


def cmd_init(args: argparse.Namespace) -> int:
    out_file = scaffold_server(args.name, Path(args.target))
    print(f"Created standalone MCP server: {out_file}")
    print(f"Test it with: mcp-lite test -- python3 {out_file}")
    return 0


def cmd_test(args: argparse.Namespace) -> int:
    cmd = args.server_cmd
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        print("Error: provide the MCP server command after '--'", file=sys.stderr)
        return 1

    report = validate_stdio_server(cmd)
    if args.json:
        print(json.dumps(asdict(report), indent=2, ensure_ascii=False))
    else:
        status = "PASSED" if report.ok else "FAILED"
        print(f"MCP Protocol Check: {status}")
        print(f"  Server: {report.server_name or '(unknown)'} | Protocol: {report.protocol_version or '(none)'}")
        print(f"  Tools ({len(report.tools)}): {', '.join(report.tools) if report.tools else 'none'}")
        for err in report.errors:
            print(f"  [ERROR] {err}")

    return 0 if report.ok else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mcp-lite",
        description="Zero-dependency Model Context Protocol (MCP) server kit, scaffolder, and protocol validator.",
    )
    parser.add_argument("--version", action="version", version=f"mcp-lite-kit {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_serve = sub.add_parser("serve", help="Run a built-in zero-dependency MCP stdio server")
    p_serve.add_argument("--preset", choices=["dev-tools", "notes"], default="dev-tools")
    p_serve.add_argument("--notes-file", default="./mcp_notes.json", help="Path for notes preset storage")
    p_serve.set_defaults(func=cmd_serve)

    p_init = sub.add_parser("init", help="Scaffold a new standalone MCP stdio server")
    p_init.add_argument("name", help="Server name (e.g. my-tools)")
    p_init.add_argument("--target", default=".", help="Output directory")
    p_init.set_defaults(func=cmd_init)

    p_test = sub.add_parser("test", help="Validate any stdio MCP server's JSON-RPC handshake & tool schemas")
    p_test.add_argument("--json", action="store_true", help="Output report as JSON")
    p_test.add_argument("server_cmd", nargs=argparse.REMAINDER, help="Command to launch server (prefix with --)")
    p_test.set_defaults(func=cmd_test)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
