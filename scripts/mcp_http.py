#!/usr/bin/env python3
"""Minimal Streamable HTTP/SSE MCP client with credential redaction."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


class McpError(RuntimeError):
    pass


SENSITIVE_QUERY_NAMES = {"apikey", "api_key", "key", "token", "access_token"}
API_KEY_ENV_NAMES = ("ZHIHUIYA_MCP_API_KEY", "Patsnap_API_KEY")


def normalize_endpoint(endpoint: str) -> str:
    parsed = urllib.parse.urlsplit(endpoint)
    if parsed.scheme != "https" or not parsed.netloc:
        raise McpError("MCP endpoint must be an absolute HTTPS URL")
    if parsed.username or parsed.password:
        raise McpError("MCP endpoint must not contain credentials")
    query = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
    if any(name.lower() in SENSITIVE_QUERY_NAMES for name, _ in query):
        raise McpError("MCP endpoint must not contain an API key; use ZHIHUIYA_MCP_API_KEY")
    return urllib.parse.urlunsplit(parsed)


class McpHttpClient:
    def __init__(self, endpoint: str, api_key: str | None = None, timeout: int = 120):
        self.endpoint = normalize_endpoint(endpoint)
        self.api_key = api_key or next(
            (os.environ.get(name) for name in API_KEY_ENV_NAMES if os.environ.get(name)),
            None,
        )
        if not self.api_key:
            raise McpError(
                "Set ZHIHUIYA_MCP_API_KEY or Patsnap_API_KEY; "
                "never store the API key in this skill"
            )
        self.timeout = timeout
        self.session_id: str | None = None
        self._next_id = 1

    def _redact(self, text: str) -> str:
        return text.replace(self.api_key, "[REDACTED]")

    def _url(self) -> str:
        parsed = urllib.parse.urlsplit(self.endpoint)
        query = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
        query.append(("apikey", self.api_key))
        return urllib.parse.urlunsplit(parsed._replace(query=urllib.parse.urlencode(query)))

    @staticmethod
    def _decode_response(body: bytes, content_type: str) -> dict[str, Any]:
        text = body.decode("utf-8-sig")
        if not text.strip():
            return {}
        if "text/event-stream" in content_type or text.lstrip().startswith("event:"):
            payloads = []
            for line in text.splitlines():
                if line.startswith("data:"):
                    value = line[5:].strip()
                    if value and value != "[DONE]":
                        payloads.append(json.loads(value))
            if not payloads:
                raise McpError("MCP server returned an empty SSE response")
            return payloads[-1]
        return json.loads(text)

    def _post(self, payload: dict[str, Any]) -> dict[str, Any]:
        headers = {
            "Accept": "application/json, text/event-stream",
            "Content-Type": "application/json",
            "MCP-Protocol-Version": "2025-03-26",
        }
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id
        request = urllib.request.Request(
            self._url(),
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                session_id = response.headers.get("Mcp-Session-Id")
                if session_id:
                    self.session_id = session_id
                result = self._decode_response(
                    response.read(), response.headers.get("Content-Type", "")
                )
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1000]
            raise McpError(f"MCP HTTP {exc.code}: {self._redact(detail)}") from exc
        except urllib.error.URLError as exc:
            raise McpError(f"MCP connection failed: {self._redact(str(exc.reason))}") from exc
        if "error" in result:
            detail = json.dumps(result["error"], ensure_ascii=False)
            raise McpError(self._redact(detail))
        return result

    def request(self, method: str, params: dict[str, Any] | None = None) -> Any:
        request_id = self._next_id
        self._next_id += 1
        response = self._post(
            {"jsonrpc": "2.0", "id": request_id, "method": method, "params": params or {}}
        )
        if response.get("id") not in (None, request_id):
            raise McpError("MCP response id does not match request id")
        return response.get("result")

    def initialize(self) -> Any:
        result = self.request(
            "initialize",
            {
                "protocolVersion": "2025-03-26",
                "capabilities": {},
                "clientInfo": {"name": "3gpp-invalidity-evidence", "version": "1.0.0"},
            },
        )
        try:
            self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})
        except McpError:
            pass
        return result

    def list_tools(self) -> list[dict[str, Any]]:
        self.initialize()
        result = self.request("tools/list") or {}
        return result.get("tools", [])

    def call_tool(self, name: str, arguments: dict[str, Any]) -> Any:
        self.initialize()
        return self.request("tools/call", {"name": name, "arguments": arguments})
