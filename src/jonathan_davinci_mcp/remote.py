"""Sessions that reach Resolve through an in-app link."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from jonathan_davinci_mcp.codec import looks_like_handle
from jonathan_davinci_mcp.errors import ResolveError, ResolveUnavailable
from jonathan_davinci_mcp.paths import mailbox_dir, read_token, session_path
from jonathan_davinci_mcp.proxy import RemoteObject


def wrap_result(session: Any, value: Any) -> Any:
    if looks_like_handle(value):
        return RemoteObject(session, value["$handle"], value.get("$kind"))
    if isinstance(value, list):
        return [wrap_result(session, item) for item in value]
    if isinstance(value, dict):
        return {key: wrap_result(session, item) for key, item in value.items()}
    return value


def unwrap_args(value: Any) -> Any:
    if isinstance(value, RemoteObject):
        return {"$handle": value._handle}
    if isinstance(value, list):
        return [unwrap_args(item) for item in value]
    if isinstance(value, tuple):
        return [unwrap_args(item) for item in value]
    if isinstance(value, dict):
        return {key: unwrap_args(item) for key, item in value.items()}
    return value


class RemoteSession:
    """Base class for HTTP and mailbox links."""

    def __init__(self, mode: str) -> None:
        self.mode = mode
        self.resolve = RemoteObject(self, "resolve", "Resolve")

    def invoke(self, handle: str, method: str, args: list[Any]) -> Any:
        payload = {
            "kind": "call",
            "handle": handle,
            "method": method,
            "args": unwrap_args(args),
        }
        return wrap_result(self, self._roundtrip(payload))

    def read_attr(self, handle: str, name: str) -> Any:
        payload = {"kind": "attr", "handle": handle, "name": name}
        return wrap_result(self, self._roundtrip(payload))

    def ping(self) -> dict[str, Any]:
        result = self._roundtrip({"kind": "ping"})
        if not isinstance(result, dict):
            return {"ok": True}
        return result

    def close(self) -> None:
        return None

    def _roundtrip(self, payload: dict[str, Any]) -> Any:
        raise NotImplementedError


class HttpSession(RemoteSession):
    mode = "http"

    def __init__(self, port: int, token: str, timeout: float = 30.0) -> None:
        super().__init__("http")
        self.port = port
        self.token = token
        self.timeout = timeout

    def _roundtrip(self, payload: dict[str, Any]) -> Any:
        body = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/rpc",
            data=body,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.token}",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise ResolveUnavailable(
                "The in-app Python link stopped answering. In Resolve, run Workspace > Scripts > "
                "Jonathan Resolve Link and leave that script running."
            ) from exc
        if not data.get("ok"):
            raise ResolveError(data.get("error") or "The Resolve link returned an error.")
        return data.get("result")


class MailboxSession(RemoteSession):
    mode = "mailbox"

    def __init__(self, token: str, timeout: float = 30.0) -> None:
        super().__init__("mailbox")
        self.token = token
        self.timeout = timeout
        self.folder = mailbox_dir()

    def _roundtrip(self, payload: dict[str, Any]) -> Any:
        request_id = f"{time.time_ns()}"
        payload = dict(payload)
        payload["id"] = request_id
        payload["token"] = self.token
        request_path = self.folder / "request.json"
        response_path = self.folder / "response.json"
        tmp_path = self.folder / "request.json.tmp"
        if response_path.exists():
            response_path.unlink()
        tmp_path.write_text(json.dumps(payload), encoding="utf-8")
        tmp_path.replace(request_path)
        deadline = time.time() + self.timeout
        while time.time() < deadline:
            if response_path.exists():
                try:
                    data = json.loads(response_path.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    time.sleep(0.05)
                    continue
                if data.get("id") != request_id:
                    time.sleep(0.05)
                    continue
                try:
                    response_path.unlink()
                except OSError:
                    pass
                if not data.get("ok"):
                    raise ResolveError(data.get("error") or "The Resolve link returned an error.")
                return data.get("result")
            time.sleep(0.05)
        raise ResolveUnavailable(
            "The in-app Lua link did not answer. In Resolve Free 21.1 or later, run "
            "Workspace > Scripts > Jonathan Resolve Link and leave it running."
        )


def load_session_record() -> dict[str, Any] | None:
    path = session_path()
    if not path.exists():
        return None
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None
    if not isinstance(record, dict):
        return None
    updated = float(record.get("updated") or 0)
    if updated and time.time() - updated > 20:
        return None
    return record


def connect_link() -> RemoteSession:
    token = read_token()
    if not token:
        raise ResolveUnavailable(
            "No link token yet. Run `jonathan-davinci-mcp install-bridge`, then start the link "
            "from Resolve's Workspace > Scripts menu."
        )
    record = load_session_record()
    if record is None:
        raise ResolveUnavailable(
            "No in-app link is running. Open DaVinci Resolve and start Workspace > Scripts > "
            "Jonathan Resolve Link."
        )
    mode = record.get("mode")
    if mode == "http":
        port = int(record["port"])
        session = HttpSession(port, token)
        session.ping()
        return session
    if mode == "mailbox":
        session = MailboxSession(token)
        session.ping()
        return session
    raise ResolveUnavailable(f"Unknown link mode: {mode}")


def write_session_record(record: dict[str, Any]) -> None:
    path = session_path()
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(json.dumps(record), encoding="utf-8")
    tmp.replace(path)
