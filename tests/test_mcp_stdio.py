import json
import subprocess
import sys


def _read_message(proc: subprocess.Popen) -> dict:
    line = proc.stdout.readline()
    assert line, "MCP server closed stdout before responding"
    return json.loads(line)


def _send(proc: subprocess.Popen, payload: dict) -> None:
    proc.stdin.write(json.dumps(payload) + "\n")
    proc.stdin.flush()


def test_mcp_server_lists_tools_over_stdio():
    proc = subprocess.Popen(
        [sys.executable, "-m", "jonathan_davinci_mcp"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=None,
        text=True,
    )
    try:
        _send(
            proc,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {},
                    "clientInfo": {"name": "jonathan-davinci-mcp-test", "version": "1.0"},
                },
            },
        )
        initialized = _read_message(proc)
        assert initialized["id"] == 1
        assert "result" in initialized
        assert initialized["result"]["serverInfo"]["name"] == "jonathan-davinci-mcp"

        _send(proc, {"jsonrpc": "2.0", "method": "notifications/initialized"})
        _send(proc, {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        listed = _read_message(proc)
        assert listed["id"] == 2
        tools = listed["result"]["tools"]
        names = {tool["name"] for tool in tools}
        assert "timeline_create" in names
        assert "clip_transform_set" in names
        assert "render_start" in names
        assert "ai_transcribe" in names
        assert "media_import" in names
        schemas = {t["name"]:t["inputSchema"] for t in tools}
        for name, schema in schemas.items():
            assert not {"args", "kwargs"}.intersection(schema.get("properties", {})), name
        assert "name" in schemas["timeline_create"]["required"]
        assert "paths" in schemas["media_import"]["properties"]
        assert not schemas["resolve_status"].get("required")
        assert len(tools) >= 120
        for tool in tools:
            assert tool["inputSchema"]["type"] == "object"
    finally:
        proc.kill()
        proc.wait(timeout=5)
