"""Blender MCP アドオンのソケット(localhost:9876)へ execute_code を直接送る。セッションにMCPツールが読み込まれていないが Blender は起動している時用。usage: python blender_socket_exec.py script.py"""
import json, socket, sys
code = open(sys.argv[1], encoding="utf-8").read()
s = socket.create_connection(("localhost", 9876), timeout=300)
s.sendall(json.dumps({"type": "execute_code", "params": {"code": code}}).encode())
buf = b""
while True:
    chunk = s.recv(65536)
    if not chunk: break
    buf += chunk
    try:
        resp = json.loads(buf.decode()); break
    except ValueError:
        continue
s.close()
if resp.get("status") == "success":
    print(resp["result"].get("result", resp["result"]))
else:
    msg = resp.get("message", resp)
    try: print(json.loads(msg)["traceback"])
    except Exception: print(msg)
    sys.exit(1)
