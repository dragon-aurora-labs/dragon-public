"""Minimal MCP stdio probe for local verification.

Starts an MCP server, initializes, lists tools, optionally calls one tool, and exits.
No model calls. Results are printed as JSON; long content is truncated.

Usage:
  python dragon_mcp_probe.py --exe <path> --arg <a> --arg <b> --cwd <dir> --list
  python dragon_mcp_probe.py ... --tool <name> --args '{"key":"value"}'
"""
import argparse
import json
import pathlib
import queue
import subprocess
import sys
import threading
import time


class MCP:
    def __init__(self, cmd, cwd, timeout=60):
        self.timeout = timeout
        self.proc = subprocess.Popen(
            cmd, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace",
            bufsize=1, shell=False,
        )
        self.q = queue.Queue()
        self.err = []
        self.next_id = 1
        threading.Thread(target=self._read_stdout, daemon=True).start()
        threading.Thread(target=self._read_stderr, daemon=True).start()

    def _read_stdout(self):
        for line in self.proc.stdout:
            self.q.put(line)
        self.q.put(None)

    def _read_stderr(self):
        for line in self.proc.stderr:
            if len(self.err) < 40:
                self.err.append(line.rstrip())

    def _send(self, obj):
        self.proc.stdin.write(json.dumps(obj) + "\n")
        self.proc.stdin.flush()

    def request(self, method, params=None, timeout=None):
        rid = self.next_id
        self.next_id += 1
        msg = {"jsonrpc": "2.0", "id": rid, "method": method}
        if params is not None:
            msg["params"] = params
        self._send(msg)
        deadline = time.monotonic() + (timeout or self.timeout)
        while time.monotonic() < deadline:
            try:
                line = self.q.get(timeout=max(0.1, deadline - time.monotonic()))
            except queue.Empty:
                break
            if line is None:
                break
            try:
                obj = json.loads(line)
            except ValueError:
                continue
            if obj.get("id") == rid:
                return obj
        raise TimeoutError(f"MCP request timed out: {method}")

    def notify(self, method, params=None):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        self._send(msg)

    def initialize(self):
        res = self.request("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "dragon-mcp-probe", "version": "1.0"},
        })
        self.notify("notifications/initialized", {})
        return res

    def close(self):
        try:
            self.proc.terminate()
            self.proc.wait(timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            try:
                self.proc.kill()
            except OSError:
                pass


def short(value, limit=3000):
    text = json.dumps(value, ensure_ascii=False)
    return text if len(text) <= limit else text[:limit] + "...[truncated]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exe", required=True)
    ap.add_argument("--arg", action="append", default=[])
    ap.add_argument("--cwd", default=".")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--tool")
    ap.add_argument("--args", default="{}")
    ap.add_argument("--args-file")
    ap.add_argument("--timeout", type=int, default=90)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    cwd = pathlib.Path(args.cwd).resolve()
    mcp = None
    try:
        mcp = MCP([args.exe, *args.arg], cwd, timeout=args.timeout)
        init = mcp.initialize()
        out = {"status": "OK", "server": init.get("result", {}).get("serverInfo"),
               "protocol": init.get("result", {}).get("protocolVersion")}
        if args.list:
            tools = mcp.request("tools/list", {})
            items = (tools.get("result") or {}).get("tools") or []
            out["tool_count"] = len(items)
            out["tools"] = [{"name": t.get("name"),
                             "description": (t.get("description") or "")[:1200],
                             "required": (t.get("inputSchema") or {}).get("required"),
                             "properties": list(((t.get("inputSchema") or {}).get("properties") or {}).keys())}
                            for t in items]
        if args.tool:
            payload = (json.loads(pathlib.Path(args.args_file).read_text(encoding="utf-8"))
                       if args.args_file else json.loads(args.args))
            call = mcp.request("tools/call", {"name": args.tool, "arguments": payload})
            out["call"] = call
        print(json.dumps(out, indent=2, ensure_ascii=False) if args.json else short(out))
        return 0
    except (OSError, ValueError, TimeoutError, KeyError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc),
                          "stderr": (mcp.err[-10:] if mcp else [])}, indent=2))
        return 2
    finally:
        if mcp:
            mcp.close()


if __name__ == "__main__":
    sys.exit(main())
