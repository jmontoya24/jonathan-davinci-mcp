import importlib.util
import json
import threading
import time
from pathlib import Path

from jonathan_davinci_mcp.paths import ensure_token
from jonathan_davinci_mcp.remote import HttpSession
from jonathan_davinci_mcp.session import clear_session, set_session
from jonathan_davinci_mcp.toolsets import clips, media, timeline
from tests.fake_resolve import build


def load_bridge():
    path = Path(__file__).resolve().parents[1] / "src" / "jonathan_davinci_mcp" / "bridges" / "Jonathan_Resolve_Link.py"
    spec = importlib.util.spec_from_file_location("jonathan_resolve_link", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_python_link_serves_timeline_tools(tmp_path, monkeypatch):
    monkeypatch.setenv("JDM_HOME", str(tmp_path))
    token = ensure_token()
    bridge = load_bridge()
    fake = build()
    stop = {"flag": False}

    thread = threading.Thread(
        target=bridge.serve,
        kwargs={"resolve": fake, "port": 0, "token": token, "stop_when": lambda: stop["flag"]},
        daemon=True,
    )
    thread.start()

    session_file = tmp_path / ".jonathan-davinci-mcp" / "session.json"
    port = None
    for _ in range(50):
        if session_file.exists():
            record = json.loads(session_file.read_text(encoding="utf-8"))
            port = record.get("port")
            if port:
                break
        time.sleep(0.05)
    assert port, "link did not publish a port"

    session = HttpSession(port, token)
    set_session(session)
    try:
        ping = session.ping()
        assert ping["ok"] is True
        listed = timeline.timeline_list()
        assert listed["ok"] is True
        assert listed["timelines"][0]["name"] == "Main"
        created = timeline.timeline_create("From Link")
        assert created["ok"] is True
        assert fake.manager.current.GetCurrentTimeline().GetName() == "From Link"
        switched = timeline.timeline_switch("Main")
        assert switched["ok"] is True
        opacity = clips.clip_composite_set(opacity=70)
        assert opacity["ok"] is True
        imported = media.media_import(["/media/linked.mov"])
        assert imported["ok"] is True
    finally:
        clear_session()
        stop["flag"] = True
        thread.join(timeout=3)
