# -*- coding: utf-8 -*-
"""Gọi cầu nối mcp-for-unity (http://127.0.0.1:8080/mcp) cho Đảo Đấu Trường.

    py -3 -I unity.py state                 -> is_playing / is_compiling
    py -3 -I unity.py refresh               -> refresh_unity (biên dịch lại script)
    py -3 -I unity.py menu "<đường menu>"   -> execute_menu_item
"""
import json
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
URL = "http://127.0.0.1:8080/mcp"


def post(body, sid=None):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(URL, data=data, method="POST")
    req.add_header("Content-Type", "application/json; charset=utf-8")
    req.add_header("Accept", "application/json, text/event-stream")
    if sid:
        req.add_header("mcp-session-id", sid)
    with urllib.request.urlopen(req, timeout=120) as r:
        sid = r.headers.get("mcp-session-id") or sid
        raw = r.read().decode("utf-8", "replace")
    out = None
    for line in raw.splitlines():
        if line.startswith("data:"):
            try:
                out = json.loads(line[5:].strip())
            except ValueError:
                pass
    if out is None and raw.strip().startswith("{"):
        out = json.loads(raw)
    return out, sid


def session():
    res, sid = post({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                     "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "arena-tool", "version": "1"}}})
    post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    return sid


def call(sid, name, args):
    res, _ = post({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}, sid)
    return res


def state(sid):
    res, _ = post({"jsonrpc": "2.0", "id": 3, "method": "resources/read", "params": {"uri": "mcpforunity://editor/state"}}, sid)
    try:
        txt = res["result"]["contents"][0]["text"]
        return json.loads(txt)
    except Exception:
        return res


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "state"
    sid = session()
    if cmd == "state":
        st = state(sid)
        d = st.get("data", st) if isinstance(st, dict) else st
        print(json.dumps(d, ensure_ascii=False)[:600])
    elif cmd == "refresh":
        print(json.dumps(call(sid, "refresh_unity", {"mode": "if_dirty", "scope": "all", "compile": "request"}), ensure_ascii=False)[:600])
    elif cmd == "menu":
        print(json.dumps(call(sid, "execute_menu_item", {"menu_path": sys.argv[2]}), ensure_ascii=False)[:600])
