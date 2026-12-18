# -*- coding: utf-8 -*-
"""直连本地 Pixso MCP (127.0.0.1:3667)，绕开 WorkBuddy 工具层。用法：
   python pixso_local.py list
   python pixso_local.py call <tool_name> '<json_args>'
"""
import os, sys, json, urllib.request

# 端口可从环境变量覆盖；未设置时用 Pixso 桌面端默认地址。
URL = os.environ.get("PIXSO_MCP_URL", "http://127.0.0.1:3667/mcp")
# 显式禁用代理，否则环境变量 HTTP_PROXY 会把 127.0.0.1 也代理掉
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
_SESSION = {"id": None}


def rpc(method, params=None, notify=False):
    body = {"jsonrpc": "2.0", "method": method}
    if params is not None:
        body["params"] = params
    if not notify:
        body["id"] = 1
    data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(URL, data=data, method="POST", headers={
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    })
    if _SESSION["id"]:
        req.add_header("Mcp-Session-Id", _SESSION["id"])
    with _OPENER.open(req, timeout=30) as r:
        sid = r.headers.get("Mcp-Session-Id")
        if sid:
            _SESSION["id"] = sid
        raw = r.read().decode("utf-8", "replace")
    # SSE 格式：多行 event:/data:，取 data: 里的 JSON
    payload = None
    for line in raw.splitlines():
        if line.startswith("data:"):
            chunk = line[5:].strip()
            if chunk:
                try:
                    payload = json.loads(chunk)
                except Exception:
                    pass
    if payload is None:
        try:
            payload = json.loads(raw)
        except Exception:
            return {"raw": raw}
    return payload


def handshake():
    r = rpc("initialize", {
        "protocolVersion": "2025-03-26",
        "capabilities": {},
        "clientInfo": {"name": "pixso-local-client", "version": "1.0"},
    })
    rpc("notifications/initialized", {}, notify=True)
    return r


def main():
    hs = handshake()
    info = hs.get("result", {}).get("serverInfo", {})
    print("[server]", info.get("name"), info.get("version"), info.get("title", ""))
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        r = rpc("tools/list", {})
        tools = r.get("result", {}).get("tools", [])
        print("[tools]", len(tools))
        for t in tools:
            req = t.get("inputSchema", {}).get("required", [])
            print(" -", t["name"], "required:", req)
    elif cmd == "call":
        name = sys.argv[2]
        args = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
        r = rpc("tools/call", {"name": name, "arguments": args})
        print(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
