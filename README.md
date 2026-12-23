<p align="center">
  <img src="assets/banner.svg" alt="mcp-lite-kit banner" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/wiss02/mcp-lite-kit/actions/workflows/ci.yml">
    <img src="https://github.com/wiss02/mcp-lite-kit/actions/workflows/ci.yml/badge.svg" alt="CI Status" />
  </a>
  <img src="https://img.shields.io/badge/python-3.10%2B-38BDF8?style=flat" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/dependencies-0%20(stdlib%20only)-34D399?style=flat" alt="Zero Dependencies" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT License" /></a>
</p>

<p align="center"><b>English</b> | <a href="README.es.md">Español</a></p>

---

**Build, run, and automatically validate Model Context Protocol (MCP) stdio servers in pure Python — zero dependencies, works with Codex, Claude Code, Cursor, and Gemini CLI.**

## Why `mcp-lite-kit`?

- **Pure stdlib JSON-RPC 2.0 stdio framework (`McpServer`):** Ship lightweight MCP tools anywhere Python 3.10+ runs (even Android/Termux, containers, and CI) without heavy SDK trees.
- **2 Ready-to-Use MCP Presets:** `dev-tools` (`format_json`, `hash_text`, `regex_test`, `generate_uuid`) and `notes` (`add_note`, `search_notes`).
- **1-Command Scaffolder (`mcp-lite init`):** Generate a new standalone MCP server script in seconds.
- **Automated Protocol Validator (`mcp-lite test`):** Spawns **any** stdio MCP server (Python, Node, Go, Rust) and verifies `initialize`, `ping`, and `tools/list` schema compliance in CI.

## Quick Start

```bash
pip install git+https://github.com/wiss02/mcp-lite-kit.git

# Validate the built-in MCP server end-to-end
mcp-lite test -- mcp-lite serve --preset dev-tools

# Scaffold your own custom MCP server
mcp-lite init my-tools
```

## Example MCP Client Config (Claude / Cursor / Codex)

```json
{
  "mcpServers": {
    "dev-tools": {
      "command": "mcp-lite",
      "args": ["serve", "--preset", "dev-tools"]
    }
  }
}
```

## License

MIT License — see [LICENSE](LICENSE).

## Protocol scope

This experimental kit implements a narrow stdio tools subset of MCP 2024-11-05; it is not a full MCP SDK or compatibility certification. Validate it against your client version. JSON-RPC malformed requests and invalid tool parameters are rejected without terminating the process; notifications do not receive responses.

## Maintenance

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md) and [CHANGELOG.md](CHANGELOG.md).
