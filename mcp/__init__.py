"""MCP server integration for the X10 SDK."""

from __future__ import annotations

__all__ = [
    "build_server",
    "X10MCPState",
    "MCPEnvironment",
]


def __getattr__(name: str):
    if name == "build_server":
        from .server import build_server as _build_server

        return _build_server
    if name in {"X10MCPState", "MCPEnvironment"}:
        from .state import MCPEnvironment, X10MCPState

        return {"X10MCPState": X10MCPState, "MCPEnvironment": MCPEnvironment}[name]
    raise AttributeError(name)


def __dir__():
    return sorted(__all__)
