"""Built-in MCP server presets (dev-tools and local notes)."""

from __future__ import annotations

import hashlib
import json
import re
import uuid
from pathlib import Path
from typing import Dict

from .server import McpServer, ToolDef


def build_dev_tools_server() -> McpServer:
    server = McpServer("mcp-lite-dev-tools", "1.0.0")

    def format_json(args: Dict[str, str]) -> str:
        raw = args.get("text", "")
        parsed = json.loads(raw)
        return json.dumps(parsed, indent=2, ensure_ascii=False, sort_keys=True)

    def hash_text(args: Dict[str, str]) -> str:
        algo = args.get("algorithm", "sha256").lower()
        if algo not in {"sha256", "sha1", "md5", "sha512"}:
            raise ValueError(f"Unsupported algorithm: {algo}")
        h = hashlib.new(algo)
        h.update(args.get("text", "").encode("utf-8"))
        return h.hexdigest()

    def regex_test(args: Dict[str, str]) -> str:
        pattern = args.get("pattern", "")
        text = args.get("text", "")
        matches = re.findall(pattern, text)
        return json.dumps({"count": len(matches), "matches": matches}, ensure_ascii=False)

    def new_uuid(_: Dict[str, str]) -> str:
        return str(uuid.uuid4())

    server.register_tool(
        ToolDef(
            name="format_json",
            description="Validate and pretty-print a JSON string.",
            input_schema={
                "type": "object",
                "properties": {"text": {"type": "string", "description": "JSON input string"}},
                "required": ["text"],
            },
            handler=format_json,
        )
    )
    server.register_tool(
        ToolDef(
            name="hash_text",
            description="Compute SHA-256, SHA-512, SHA-1, or MD5 hash of text.",
            input_schema={
                "type": "object",
                "properties": {
                    "text": {"type": "string"},
                    "algorithm": {"type": "string", "default": "sha256"},
                },
                "required": ["text"],
            },
            handler=hash_text,
        )
    )
    server.register_tool(
        ToolDef(
            name="regex_test",
            description="Run a Python regex pattern against text and return matches.",
            input_schema={
                "type": "object",
                "properties": {
                    "pattern": {"type": "string"},
                    "text": {"type": "string"},
                },
                "required": ["pattern", "text"],
            },
            handler=regex_test,
        )
    )
    server.register_tool(
        ToolDef(
            name="generate_uuid",
            description="Generate a random UUID v4 identifier.",
            input_schema={"type": "object", "properties": {}},
            handler=new_uuid,
        )
    )
    return server


def build_notes_server(notes_file: Path) -> McpServer:
    server = McpServer("mcp-lite-notes", "1.0.0")

    def _load() -> list:
        if not notes_file.is_file():
            return []
        return json.loads(notes_file.read_text(encoding="utf-8"))

    def _save(items: list) -> None:
        notes_file.parent.mkdir(parents=True, exist_ok=True)
        notes_file.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")

    def add_note(args: Dict[str, str]) -> str:
        items = _load()
        note = {"id": str(uuid.uuid4())[:8], "title": args["title"], "body": args["body"]}
        items.append(note)
        _save(items)
        return f"Saved note {note['id']}: {note['title']}"

    def search_notes(args: Dict[str, str]) -> str:
        query = args.get("query", "").lower()
        hits = [n for n in _load() if query in n["title"].lower() or query in n["body"].lower()]
        return json.dumps(hits, indent=2, ensure_ascii=False)

    server.register_tool(
        ToolDef(
            name="add_note",
            description="Save a persistent local note with a title and body.",
            input_schema={
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "body": {"type": "string"},
                },
                "required": ["title", "body"],
            },
            handler=add_note,
        )
    )
    server.register_tool(
        ToolDef(
            name="search_notes",
            description="Search saved local notes by keyword.",
            input_schema={
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
            handler=search_notes,
        )
    )
    return server
