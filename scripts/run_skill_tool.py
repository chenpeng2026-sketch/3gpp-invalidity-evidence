#!/usr/bin/env python3
"""Discover, validate, and call the MCP servers used by this skill."""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any

from mcp_http import McpError, McpHttpClient


DEFAULT_ENDPOINTS = {
    "telecom": "https://connect.zhihuiya.com/b4ba15/fundamental-mcp",
    "patent": "https://connect.zhihuiya.com/1458a4/mcp",
}

REQUIRED_TOOLS = {
    "telecom": {"search_standards", "fetch_standard_section", "search_tdocs", "fetch_tdocs"},
    "patent": {"search_patents", "bibliography", "claims", "description"},
}


def endpoint(server: str) -> str:
    env_name = f"ZHIHUIYA_{server.upper()}_MCP_ENDPOINT"
    return os.environ.get(env_name, DEFAULT_ENDPOINTS[server])


def client(server: str, timeout: int) -> McpHttpClient:
    return McpHttpClient(endpoint(server), timeout=timeout)


def parse_arguments(raw: list[str]) -> dict[str, Any]:
    joined = " ".join(raw)
    try:
        value = json.loads(joined)
    except json.JSONDecodeError as exc:
        raise McpError(f"Invalid --arguments JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise McpError("--arguments must decode to a JSON object")
    return value


def print_json(value: Any) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2))


def check_tools(timeout: int) -> dict[str, Any]:
    report: dict[str, Any] = {}
    failed = False
    for server in DEFAULT_ENDPOINTS:
        tools = client(server, timeout).list_tools()
        names = {tool.get("name") for tool in tools}
        missing = sorted(REQUIRED_TOOLS[server] - names)
        report[server] = {
            "status": "ok" if not missing else "missing required tools",
            "required": sorted(REQUIRED_TOOLS[server]),
            "missing": missing,
            "available_count": len(tools),
        }
        failed = failed or bool(missing)
    report["status"] = "ok" if not failed else "incomplete"
    return report


def main() -> int:
    # TDoc full text can contain Unicode characters that are not representable in
    # the Windows console's legacy code page. Keep evidence output lossless.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="strict")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="List, validate, or call the patent and telecom MCP tools securely."
    )
    parser.add_argument("--timeout", type=int, default=120)
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list", help="Run tools/list")
    list_parser.add_argument("--server", choices=DEFAULT_ENDPOINTS, required=True)
    subparsers.add_parser("list-all", help="List tools on both MCP servers")
    subparsers.add_parser("check", help="Verify required tool names on both MCP servers")

    call_parser = subparsers.add_parser("call", help="Run tools/call")
    call_parser.add_argument("--server", choices=DEFAULT_ENDPOINTS, required=True)
    call_parser.add_argument("--tool", required=True)
    call_parser.add_argument(
        "--arguments",
        nargs=argparse.REMAINDER,
        default=["{}"],
        help="JSON object; this must be the final command-line option",
    )

    args = parser.parse_args()
    try:
        if args.command == "list":
            print_json(client(args.server, args.timeout).list_tools())
        elif args.command == "list-all":
            print_json(
                {name: client(name, args.timeout).list_tools() for name in DEFAULT_ENDPOINTS}
            )
        elif args.command == "check":
            report = check_tools(args.timeout)
            print_json(report)
            return 0 if report["status"] == "ok" else 3
        else:
            print_json(
                client(args.server, args.timeout).call_tool(
                    args.tool, parse_arguments(args.arguments)
                )
            )
        return 0
    except McpError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
