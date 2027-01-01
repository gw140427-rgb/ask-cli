#!/usr/bin/env python3
"""Mock OpenAI-compatible / NeoOS server for ask-cli's regression tests.

The answer is chosen by a ``MODE:<name>`` token in the last user message, so a
test sends the mode as its prompt. Every request is recorded — method, path,
``Authorization`` header, parsed payload and raw body length — so a test can
assert what ask-cli actually put on the wire instead of guessing.

Run standalone for manual poking::

    python3 tests/mock_server.py [port] [logfile]
"""
from __future__ import annotations

import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DEFAULT_COMMAND = {
    "command": "echo hello",
    "explanation": "인사말을 출력합니다.",
    "breakdown": [{"flag": "echo", "desc": "문자열 출력"}],
}

REDIRECT_CODES = (301, 302, 303, 307, 308)

_STANDALONE_STATE = None
_LOG_PATH = None


class State:
    """Requests one server has seen, in arrival order."""

    def __init__(self):
        self.entries = []
        self._lock = threading.Lock()

    def add(self, entry):
        with self._lock:
            self.entries.append(entry)

    def clear(self):
        with self._lock:
            self.entries = []

    def all(self):
        with self._lock:
            return list(self.entries)

    def paths(self):
        return [entry["path"] for entry in self.all()]


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):  # keep the test output clean
        pass

    # -- helpers ---------------------------------------------------------
    @property
    def state(self):
        return getattr(self.server, "state", None) or _STANDALONE_STATE

    def _send(self, code, body, content_type="application/json", headers=None):
        if isinstance(body, (dict, list)):
            raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
        elif isinstance(body, str):
            raw = body.encode("utf-8")
        else:
            raw = body or b""
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        try:
            self.wfile.write(raw)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _chat_body(self, payload, content, finish_reason="stop", usage=True):
        body = {
            "id": "chatcmpl-test",
            "object": "chat.completion",
            "model": payload.get("model") or "mock",
            "choices": [{
                "index": 0,
                "message": {"role": "assistant", "content": content},
                "finish_reason": finish_reason,
            }],
        }
        if usage:
            body["usage"] = {"prompt_tokens": 11, "completion_tokens": 7, "total_tokens": 18}
        return body

    def _record(self, entry):
        if self.state is not None:
            self.state.add(entry)
        if _LOG_PATH:
            with open(_LOG_PATH, "a", encoding="utf-8") as handle:
                handle.write(json.dumps(entry, ensure_ascii=False) + "\n")

    # -- verbs -----------------------------------------------------------
    def do_GET(self):
        self._record({"method": "GET", "path": self.path,
                      "auth": self.headers.get("Authorization"),
                      "raw_len": 0, "payload": {}})
        if self.path.startswith("/page"):
            body = ("<!DOCTYPE html><html><head><title>테스트 문서</title>"
                    "<script>alert('x')</script></head><body>"
                    "<h1>본문 제목</h1><p>본문 &amp; 내용입니다.</p></body></html>")
            return self._send(200, body, content_type="text/html; charset=utf-8")
        self._send(200, {"ok": True, "provider": "mock"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception:
            payload = {"_unparsed": raw[:200].decode("utf-8", "replace")}
        self._record({
            "method": "POST",
            "path": self.path,
            "auth": self.headers.get("Authorization"),
            "raw_len": len(raw),
            "payload": payload,
        })

        redirect = getattr(self.server, "redirect_code", None)
        if redirect in REDIRECT_CODES and self.path != "/other":
            port = getattr(self.server, "redirect_port", None) or self.server.server_address[1]
            self._send(redirect, "", headers={"Location": f"http://127.0.0.1:{port}/other"})
            return

        messages = payload.get("messages") or []
        latest = [str(message.get("content") or "") for message in messages if isinstance(message, dict)]
        mode = ""
        # Every message is scanned: in the v1.4.0 tool loop the retry's last
        # message is the tool result, so the MODE token lives in history.
        for text in latest:
            for token in text.split():
                if token.startswith("MODE:"):
                    mode = token[5:]
                    break

        def command(body):
            return self._send(200, self._chat_body(payload, json.dumps(body, ensure_ascii=False)))

        # v1.4.0 tool loop: the first request gets a tool call, and the retry
        # (which carries the tool result as its last message) gets the answer.
        latest = [str(message.get("content") or "") for message in messages if isinstance(message, dict)]
        saw_tool_result = any("[web_search 결과" in text or "[fetch_url 결과" in text for text in latest)
        if mode == "TOOLSEARCH":
            if saw_tool_result:
                return self._send(200, self._chat_body(payload, "검색 결과로 답한 최종 답변"))
            return command({"tool": "web_search", "args": {"query": "mock 쿼리"}})
        if mode == "TOOLFETCH":
            if saw_tool_result:
                return self._send(200, self._chat_body(payload, "페이지를 가져오지 못했어 (mock)"))
            port = self.server.server_address[1]
            return command({"tool": "fetch_url", "args": {"url": f"http://127.0.0.1:{port}/page"}})
        if mode == "TOOLONLY":
            # An endless tool caller: the round cap must still end the answer.
            return command({"tool": "fetch_url", "args": {"url": "http://127.0.0.1:9/loop"}})

        if mode == "COMMAND":
            return command(DEFAULT_COMMAND)
        if mode == "MULTILINE":
            return command({"command": "echo one\necho two", "explanation": "두 줄"})
        if mode == "RMROOT":
            return command({"command": "rm -rf /", "explanation": "위험"})
        if mode == "SHELL":
            return command({"command": "printf 'shell=%s\\n' \"$0\"", "explanation": "셸 확인"})
        if mode == "REPLY":
            # NeoOS /api/chat: a plain text key, no choices array.
            return self._send(200, {
                "reply": "안녕", "model": "google/gemma-4-31b-it:free",
                "provider": "openrouter", "mode": "ask",
                "usage": {"prompt_tokens": 3, "completion_tokens": 2},
            })
        if mode == "ANSI":
            return self._send(200, self._chat_body(payload, "\x1b[2J\x1b[H\x1b[31m안녕\x1b[0m"))
        if mode in ("EMPTYUSAGE", "EMPTYNOUSAGE"):
            body = self._chat_body(payload, None, finish_reason="length", usage=mode == "EMPTYUSAGE")
            return self._send(200, body)
        if mode == "ERRORSTRING":
            # The live NeoOS 502 shape: human text in "message", code in "error".
            return self._send(502, {
                "error": "UPSTREAM_ERROR",
                "upstreamStatus": 429,
                "message": "모델 서버가 오류를 돌려줬어: Provider returned error (제공자 쪽 무료 한도에 걸렸어. 조금 뒤에 다시 시도해줘)",
            })
        if mode == "QUOTA429":
            return self._send(429, {
                "error": "quota_exceeded",
                "window": "weekly",
                "reset_at": "2026-12-07T00:00:00Z",
                "message": "주간 한도를 다 썼어.",
            })
        if mode == "401":
            return self._send(401, {"error": {"message": "Invalid API key provided"}})
        if mode == "ERRORANSI":
            return self._send(400, {"error": {"message": "bad request \x1b[2J\x1b[31mred"}})
        return self._send(200, self._chat_body(payload, "일반 답"))


def start(state=None):
    """Start a mock server on a free port and return it (threaded, daemon)."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.state = state if state is not None else State()
    server.redirect_code = None
    server.redirect_port = None
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def main(argv):
    global _STANDALONE_STATE, _LOG_PATH
    port = int(argv[1]) if len(argv) > 1 else 8765
    _LOG_PATH = argv[2] if len(argv) > 2 else None
    _STANDALONE_STATE = State()
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.state = _STANDALONE_STATE
    print(f"mock server on http://127.0.0.1:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main(sys.argv)
