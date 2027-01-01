#!/usr/bin/env python3
"""ask-cli regression suite (standard library only).

Everything runs against the mock HTTP server in ``mock_server.py`` — no API
key, no network, no real shell command is executed.

    python3 -m unittest discover -s tests -v
    python3 tests/test_ask_cli.py            # same thing

The suites cover the v1.3.7 sweep (redirects that must keep the POST body,
the dangerous-command guard, gateway error bodies, the NeoOS provider, ANSI
filtering, model migrations and the installer's awk-free checksum step), the
v1.3.9 sweep (the weekly-limit gauge, /model custom without an endpoint, the
wizard's bad menu pick, chat history roles after a failed turn, system paths
in the command guard, dated model snapshots and release integrity), and the
v1.4.0 sweep: the web_search/fetch_url tool loop, the private-address fetch
guard, page text extraction, and the key-free Christmas egg.
"""
from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))

import mock_server  # noqa: E402

# ask.py builds its paths at import time; keep the unit suite out of ~/.config.
_UNIT_HOME = tempfile.mkdtemp(prefix="askcli-unit-")
os.environ["ASK_HOME"] = _UNIT_HOME


def _load_ask_module():
    spec = importlib.util.spec_from_file_location("askcli", ROOT / "ask.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


askcli = _load_ask_module()


class GuardTests(unittest.TestCase):
    """Pure functions: no server, no config, no subprocess."""

    DANGEROUS = (
        # the v1.3.6 patterns that already worked
        "rm -rf /",
        "rm -rf /*",
        "rm -rf ~",
        "rm -rf $HOME",
        "rm -rf --no-preserve-root /",
        "chmod -R 777 /",
        "mkfs.ext4 /dev/sda1",
        "dd if=/dev/zero of=/dev/sda",
        ":(){ :|:& };:",
        # the bypasses the audit found
        'rm -rf "/"',
        "rm -rf '/'",
        "rm -rf ~/",
        "rm -rf $HOME/",
        "rm -r -f /",
        "cd / && rm -rf *",
        "chmod -R 777 /*",
        "sudo rm -rf /usr",
        "rm -rf /etc",
        # neighbours of the same bypass
        "sudo -u root rm -rf /",
        "env -i rm -rf /",
        "rm -rf //",
        "cd ~ && rm -rf *",
        "cd /usr; rm -rf *",
        "rm -rf /var/",
        "shred -u /dev/sdb",
        # inside a system root, not only the root itself (v1.3.9)
        "rm -rf /etc/passwd",
        "rm -rf /usr/local/lib/node_modules",
        "rmdir /etc/nginx",
        "truncate -s 0 /var/log/syslog",
        "chmod -R 777 /var/www",
        "chown -R nobody /usr/local",
    )

    SAFE = (
        "rm -rf ./build",
        "rm -rf /home/user/tmp/x",
        "rm -rf ~/project/build",
        "chmod -R 755 ./dist",
        "docker system prune -a --volumes",
        "ls -la",
        "grep -rn 'rm -rf' .",
        "dd if=input.img of=/home/user/out.img",
        "echo hello",
        # a project folder in a home directory stays a normal cleanup (v1.3.9)
        "rm -rf /home/user/project",
        "rm -rf /home/user/site/*",
        "chmod -R 755 /home/user/site",
        "truncate -s 0 ./notes.txt",
    )

    def test_dangerous_commands_are_always_flagged(self):
        for command in self.DANGEROUS:
            with self.subTest(command=command):
                self.assertIsNotNone(
                    askcli.dangerous_command_reason(command),
                    f"{command!r} must ask for confirmation even with -y",
                )

    def test_specific_folder_cleanup_is_not_flagged(self):
        for command in self.SAFE:
            with self.subTest(command=command):
                self.assertIsNone(askcli.dangerous_command_reason(command))

    def test_model_lineup_is_current(self):
        self.assertEqual(askcli.PROVIDERS["openai"]["default_model"], "gpt-6.2-sol")
        self.assertEqual(askcli.PROVIDERS["custom"]["default_model"], "gpt-6.2-sol")
        self.assertIsNone(askcli.PROVIDERS["gemini"]["daily_limit"])

    def test_old_model_migrations(self):
        expected = {
            ("openai", "gpt-5"): "gpt-6.2-sol",
            ("openai", "gpt-5-mini"): "gpt-6.1-terra",
            ("openai", "gpt-5-nano"): "gpt-6-luna",
            ("openai", "gpt-4o"): "gpt-6-luna",
            ("openai", "gpt-4o-mini"): "gpt-6-luna",
            ("openai", "gpt-4.1"): "gpt-6-luna",
            ("openai", "gpt-4.1-mini"): "gpt-6-luna",
            ("gemini", "gemini-2.5-pro"): "gemini-3.8-flash",
            ("gemini", "gemini-2.5-flash"): "gemini-3.5-flash-lite",
            ("gemini", "gemini-4-argon"): "gemini-4-carbon",
            ("openai", "o3"): "gpt-6.2-sol",
            ("openai", "o3-pro"): "gpt-6.2-sol",
            ("openai", "gpt-5-pro"): "gpt-6.2-sol",
        }
        for key, replacement in expected.items():
            with self.subTest(model=key):
                self.assertEqual(askcli.OLD_MODELS.get(key), replacement)

    def test_dated_snapshots_follow_their_base_model(self):
        # A saved snapshot name retires with the model it snapshots.
        self.assertEqual(askcli.replaced_model("openai", "gpt-5-2025-08-07"), "gpt-6.2-sol")
        self.assertEqual(askcli.replaced_model("openai", "gpt-4o-2024-08-06"), "gpt-6-luna")
        self.assertEqual(askcli.replaced_model("openai", "gpt-6.2-sol"), "")

    def test_command_shell_falls_back_to_a_real_shell(self):
        original = os.environ.pop("SHELL", None)
        try:
            shell = askcli.command_shell()
        finally:
            if original is not None:
                os.environ["SHELL"] = original
        if shutil.which("bash"):
            # /bin/sh is dash and rejects the zsh/fish syntax the model wrote.
            self.assertNotEqual(shell, "/bin/sh")
        if shell:
            self.assertTrue(os.access(shell, os.X_OK))

    def test_command_shell_respects_shell_env(self):
        if not os.path.isfile("/bin/sh"):
            self.skipTest("/bin/sh not present (Termux)")
        original = os.environ.get("SHELL")
        os.environ["SHELL"] = "/bin/sh"
        try:
            self.assertEqual(askcli.command_shell(), "/bin/sh")
        finally:
            if original is None:
                os.environ.pop("SHELL", None)
            else:
                os.environ["SHELL"] = original

    def test_history_roles_alternate(self):
        history = askcli.normalize_history([
            {"role": "user", "content": "q1"},
            {"role": "assistant", "content": "a1"},
            {"role": "user", "content": "failed"},
            {"role": "user", "content": "q2"},
        ])
        self.assertEqual([m["role"] for m in history], ["user", "assistant", "user"])
        self.assertIn("failed", history[-1]["content"])
        self.assertIn("q2", history[-1]["content"])

    def test_history_drops_a_leading_assistant_reply(self):
        history = askcli.normalize_history([
            {"role": "assistant", "content": "old answer"},
            {"role": "user", "content": "q"},
        ])
        self.assertEqual([m["role"] for m in history], ["user"])

    def test_redirect_without_location_explains_itself(self):
        error = urllib.error.HTTPError("https://x/v1/chat", 302, "Found", {}, io.BytesIO(b""))
        message = askcli.http_error_message(error, "custom", "m", "https://x/v1/chat")
        self.assertIn("리다이렉트", message)
        self.assertIn("Location", message)

    def test_provider_timeouts(self):
        self.assertEqual(askcli.provider_timeout({"provider": "openai"}), 30)
        self.assertEqual(askcli.provider_timeout({"provider": "claude"}), 90)
        self.assertEqual(askcli.provider_timeout({"provider": "neoos"}), 60)
        self.assertEqual(askcli.provider_timeout({"provider": "ollama"}), 180)
        self.assertEqual(askcli.provider_timeout({"provider": "claude", "timeout": 15}), 15)

    def test_neoos_and_openrouter_are_available(self):
        self.assertIn("neoos", askcli.PROVIDERS)
        self.assertIn("openrouter", askcli.PROVIDERS)
        self.assertTrue(askcli.PROVIDERS["neoos"]["model_optional"])
        self.assertIn("neoos", askcli.KEYLESS_PROVIDERS)
        self.assertTrue(askcli.PROVIDERS["openrouter"]["default_model"].endswith(":free"))

    def test_error_message_prefers_the_human_text(self):
        body = json.dumps({
            "error": "UPSTREAM_ERROR",
            "upstreamStatus": 429,
            "message": "무료 한도에 걸렸어. 조금 뒤에 다시 시도해줘",
        })
        message = askcli.extract_error_message(body)
        self.assertIn("무료 한도에 걸렸어", message)
        self.assertIn("UPSTREAM_ERROR", message)
        self.assertIn("업스트림 429", message)

    def test_error_message_shapes(self):
        self.assertEqual(
            askcli.extract_error_message(json.dumps({"error": {"message": "Invalid API key"}})),
            "Invalid API key",
        )
        self.assertEqual(
            askcli.extract_error_message(json.dumps({"detail": "quota exhausted"})),
            "quota exhausted",
        )
        self.assertEqual(askcli.extract_error_message("plain text failure"), "plain text failure")

    def test_error_message_drops_control_characters(self):
        message = askcli.extract_error_message(json.dumps({"error": {"message": "bad \x1b[2Jred"}}))
        self.assertNotIn("\x1b", message)

    def test_schemeless_endpoint_is_redacted(self):
        redacted = askcli.redact_url("api.example.com/v1/chat?key=sk-SECRET-123")
        self.assertNotIn("SECRET", redacted)

    def test_control_filter_keeps_layout(self):
        dirty = "첫 줄\n\t들여쓴 줄\x1b[2J"
        clean = askcli._strip_control(dirty)
        self.assertEqual(clean, "첫 줄\n\t들여쓴 줄")


class ServerCase(unittest.TestCase):
    """A mock server plus a throwaway ASK_HOME for each test."""

    @classmethod
    def setUpClass(cls):
        cls.server = mock_server.start()
        cls.other = mock_server.start()
        cls.port = cls.server.server_address[1]
        cls.other_port = cls.other.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.other.shutdown()
        cls.other.server_close()

    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="askcli-home-")
        self.state = mock_server.State()
        self.server.state = self.state
        self.other.state = mock_server.State()
        self.server.redirect_code = None
        self.server.redirect_port = None

    def tearDown(self):
        shutil.rmtree(self.home, ignore_errors=True)

    # -- helpers ---------------------------------------------------------
    def endpoint(self, path="/v1/chat/completions"):
        return f"http://127.0.0.1:{self.port}{path}"

    def write_config(self, provider="custom", model="test-model", key="test-key",
                     endpoint=None, **extra):
        data = {
            "provider": provider,
            "model": model,
            "endpoint": endpoint if endpoint is not None else self.endpoint(),
        }
        if key:
            data["keys"] = {provider: key}
        data.update(extra)
        (Path(self.home) / "config.json").write_text(json.dumps(data), encoding="utf-8")
        return data

    def run_ask(self, *args, stdin="", drop=()):
        env = {k: v for k, v in os.environ.items() if not k.endswith(("_API_KEY", "_TOKEN"))}
        env["ASK_HOME"] = self.home
        env["NO_COLOR"] = "1"
        for name in ("ASK_API_KEY", "GROQ_API_KEY", "NEOOS_TOKEN", *drop):
            env.pop(name, None)
        return subprocess.run(
            [sys.executable, str(ROOT / "ask.py"), *args],
            input=stdin, text=True, capture_output=True, env=env, timeout=120,
        )

    def posts(self, state=None):
        return [entry for entry in (state or self.state).all() if entry["method"] == "POST"]


class RedirectTests(ServerCase):

    def _redirect(self, code, target_port=None):
        self.write_config()
        self.server.redirect_code = code
        self.server.redirect_port = target_port or self.port
        return self.run_ask("MODE:COMMAND", "-d")

    def test_every_redirect_code_keeps_post_body_and_key(self):
        for code in (301, 302, 303, 307, 308):
            with self.subTest(code=code):
                self.state.clear()
                result = self._redirect(code)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("echo hello", result.stdout)
                posts = self.posts()
                self.assertEqual(len(posts), 2, f"{code}: expected the retry to be sent")
                self.assertEqual(posts[1]["path"], "/other")
                self.assertEqual(posts[1]["method"], "POST")
                self.assertEqual(posts[1]["payload"], posts[0]["payload"])
                self.assertEqual(posts[1]["raw_len"], posts[0]["raw_len"])
                self.assertEqual(posts[1]["auth"], "Bearer test-key")

    def test_cross_origin_redirect_keeps_body_but_drops_the_key(self):
        result = self._redirect(302, target_port=self.other_port)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("echo hello", result.stdout)
        posts = self.posts(state=self.other.state)
        self.assertEqual(len(posts), 1)
        self.assertEqual(posts[0]["method"], "POST")
        self.assertEqual(posts[0]["payload"]["messages"][-1]["content"], "MODE:COMMAND")
        self.assertIsNone(posts[0]["auth"])


class ErrorAndProviderTests(ServerCase):

    def test_empty_reply_keeps_reported_tokens_without_estimating_or_retrying(self):
        self.write_config()
        for mode in ("EMPTYUSAGE", "EMPTYNOUSAGE"):
            result = self.run_ask("MODE:" + mode)
            self.assertEqual(result.returncode, 1)
            self.assertIn("빈 응답", result.stderr)
        self.assertEqual(len(self.state.all()), 2)

        limits = self.run_ask("--limits")
        self.assertIn("성공 0 / 실패 2", limits.stdout)
        self.assertIn("입력 11 / 출력 7", limits.stdout)
        self.assertIn("API 보고값", limits.stdout)
        day, = json.loads((Path(self.home) / "usage.json").read_text(encoding="utf-8")).values()
        self.assertEqual(day["total"], day["by_provider"]["custom"])
        self.assertEqual(day["by_model"], {"test-model": 2})

    def test_gateway_error_keeps_korean_message_and_upstream_status(self):
        self.write_config()
        result = self.run_ask("MODE:ERRORSTRING")
        self.assertEqual(result.returncode, 1)
        self.assertIn("무료 한도에 걸렸어", result.stderr)
        self.assertIn("UPSTREAM_ERROR", result.stderr)
        self.assertIn("업스트림 429", result.stderr)

    def test_429_shows_window_and_reset_time(self):
        self.write_config()
        result = self.run_ask("MODE:QUOTA429")
        self.assertEqual(result.returncode, 1)
        self.assertIn("주간 한도", result.stderr)
        self.assertIn("12-07 00:00Z", result.stderr)
        self.assertIn("주간 한도를 다 썼어", result.stderr)

    def test_neoos_reply_is_read_and_mode_is_sent(self):
        self.write_config(provider="neoos", model="", key=None,
                          endpoint=self.endpoint("/api/chat"), daily_limit=40)
        result = self.run_ask("-c", "MODE:REPLY")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("안녕", result.stdout)
        self.assertNotIn("빈 응답", result.stdout)
        posts = self.posts()
        self.assertEqual(posts[0]["path"], "/api/chat")
        self.assertEqual(posts[0]["payload"].get("mode"), "ask")
        self.assertNotIn("model", posts[0]["payload"])
        self.assertIn("messages", posts[0]["payload"])
        self.assertIsNone(posts[0]["auth"])

    def test_chat_answer_control_characters_are_stripped(self):
        self.write_config()
        result = self.run_ask("-c", "MODE:ANSI")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("안녕", result.stdout)
        self.assertNotIn("\x1b", result.stdout)

    def test_failed_turn_keeps_the_user_message_in_the_session(self):
        self.write_config()
        result = self.run_ask("-c", stdin="MODE:401\nhello again\n/exit\n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        sessions = list((Path(self.home) / "sessions").glob("*.json"))
        self.assertEqual(len(sessions), 1)
        messages = json.loads(sessions[0].read_text(encoding="utf-8"))["messages"]
        self.assertEqual(messages[0]["role"], "user")
        self.assertEqual(messages[0]["content"], "MODE:401")
        self.assertEqual([m["content"] for m in messages if m["role"] == "user"][-1], "hello again")

    def test_schemeless_endpoint_does_not_leak_the_key(self):
        self.write_config(endpoint="api.example.com/v1/chat/completions?key=sk-SECRET-123")
        result = self.run_ask("MODE:COMMAND", "-d")
        self.assertEqual(result.returncode, 1)
        self.assertIn("엔드포인트 형식이 올바르지 않습니다", result.stderr)
        self.assertNotIn("SECRET", result.stderr)

    def test_gemini_limit_is_reported_as_unknown(self):
        self.write_config(provider="gemini", model="gemini-4-hydrogen", key="g-key")
        result = self.run_ask("--limits")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("숫자 미공개", result.stdout)

    def test_old_model_is_migrated_in_the_config_file(self):
        self.write_config(provider="openai", model="gpt-5", key="sk-test")
        result = self.run_ask("--limits")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("gpt-6.2-sol", result.stderr)
        saved = json.loads((Path(self.home) / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["model"], "gpt-6.2-sol")


class CommandExecutionTests(ServerCase):

    def test_multiline_command_never_runs_with_yes(self):
        self.write_config()
        result = self.run_ask("MODE:MULTILINE", "-y")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("줄바꿈", result.stdout)
        self.assertIn("실행을 건너뛰었습니다", result.stdout)
        self.assertNotIn("실행 중:", result.stdout)

    def test_dangerous_command_asks_even_with_yes(self):
        self.write_config()
        result = self.run_ask("MODE:RMROOT", "-y")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("위험할 수 있는 명령입니다", result.stdout)
        self.assertIn("실행을 건너뛰었습니다", result.stdout)
        self.assertNotIn("실행 중:", result.stdout)


class LimitsAndSwitchTests(ServerCase):
    """v1.3.9: the weekly gauge and the /model paths that saved broken config."""

    def test_weekly_limit_gauge_counts_the_whole_week(self):
        self.write_config(provider="neoos", model="", key=None,
                          endpoint=self.endpoint("/api/chat"), daily_limit=40)
        bucket = {"total": {"requests": 10},
                  "by_provider": {"neoos": {"requests": 10, "ok": 10}}}
        today = datetime.now().date()
        usage = {(today - timedelta(days=offset)).strftime("%Y-%m-%d"): bucket
                 for offset in range(5)}
        (Path(self.home) / "usage.json").write_text(json.dumps(usage), encoding="utf-8")
        result = self.run_ask("--limits")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("50 / 40회", result.stdout)
        self.assertIn("이번 주 누적 50회", result.stdout)
        self.assertIn("100.0%", result.stdout)

    def test_model_custom_without_saved_endpoint_is_refused(self):
        self.write_config(provider="groq", model="m", key="g-key",
                          endpoint="https://api.groq.com/openai/v1/chat/completions")
        result = self.run_ask("-c", stdin="/model custom\n/exit\n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("사용자 지정 엔드포인트가 아직 없습니다", result.stdout)
        saved = json.loads((Path(self.home) / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["provider"], "groq")
        self.assertEqual(saved["endpoint"], "https://api.groq.com/openai/v1/chat/completions")

    def test_model_custom_restores_a_saved_endpoint(self):
        self.write_config(provider="groq", model="m", key="g-key",
                          custom_endpoint=self.endpoint(), custom_model="local-model")
        result = self.run_ask("-c", stdin="/model custom\n/exit\n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("제공자 전환: custom / local-model", result.stdout)
        saved = json.loads((Path(self.home) / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["provider"], "custom")
        self.assertEqual(saved["endpoint"], self.endpoint())

    def test_wizard_bad_choice_changes_nothing(self):
        original = self.write_config(provider="custom", model="my-model", key="secret",
                                     endpoint=self.endpoint())
        result = self.run_ask("--config", stdin="12\n")
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("1-11 사이 번호", result.stderr)
        saved = json.loads((Path(self.home) / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["provider"], original["provider"])
        self.assertEqual(saved["model"], original["model"])
        self.assertEqual(saved["endpoint"], original["endpoint"])


class ChatHistoryTests(ServerCase):
    """v1.3.9: roles on the wire, and an honest session-save report."""

    def test_failed_turn_does_not_send_two_user_messages(self):
        self.write_config()
        result = self.run_ask("-c", stdin="MODE:401\nhello again\n/exit\n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        posts = self.posts()
        self.assertEqual(len(posts), 2)
        messages = posts[1]["payload"]["messages"]
        self.assertEqual([m["role"] for m in messages], ["system", "user"])
        self.assertIn("MODE:401", messages[-1]["content"])
        self.assertIn("hello again", messages[-1]["content"])

    def test_successful_turns_keep_alternating_roles(self):
        self.write_config()
        self.run_ask("-c", stdin="one\ntwo\n/exit\n")
        posts = self.posts()
        self.assertEqual([m["role"] for m in posts[1]["payload"]["messages"]],
                         ["system", "user", "assistant", "user"])

    def test_blocked_session_dir_is_not_reported_as_saved(self):
        self.write_config()
        (Path(self.home) / "sessions").write_text("not a folder", encoding="utf-8")
        result = self.run_ask("-c", stdin="hi\n/exit\n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("세션 저장:", result.stdout)
        self.assertEqual(result.stderr.count("저장 실패"), 1)


class ShellFallbackTests(ServerCase):

    def test_command_runs_in_the_login_shell_when_shell_is_unset(self):
        if not shutil.which("bash"):
            self.skipTest("bash not installed")
        self.write_config()
        result = self.run_ask("MODE:SHELL", "-y", drop=("SHELL",))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("shell=", result.stdout)
        self.assertNotIn("shell=/bin/sh", result.stdout)


class WebToolUnitTests(unittest.TestCase):
    """v1.4.0 pieces that need no server: protocol, guard, extraction, dates."""

    def test_tool_call_shapes(self):
        self.assertEqual(
            askcli.parse_tool_call('{"tool": "web_search", "args": {"query": "x"}}'),
            {"tool": "web_search", "args": {"query": "x"}},
        )
        fenced = '```json\n{"tool": "fetch_url", "args": {"url": "https://example.com"}}\n```'
        self.assertEqual(askcli.parse_tool_call(fenced)["tool"], "fetch_url")
        # Some models send args as a JSON string instead of an object.
        as_string = '{"tool":"fetch_url","args":"{\\"url\\":\\"https://a.b\\"}"}'
        self.assertEqual(askcli.parse_tool_call(as_string)["args"], {"url": "https://a.b"})
        # A plain answer is not a tool call, and neither is a command JSON.
        self.assertIsNone(askcli.parse_tool_call("그냥 답변입니다."))
        self.assertIsNone(askcli.parse_tool_call('{"command": "echo hi", "explanation": "설명"}'))
        # An unknown tool reaches run_tool, which hands the model an error.
        self.assertIn("알 수 없는 도구", askcli.run_tool("rm_rf", {}))

    def test_fetch_guard_refuses_local_and_non_http(self):
        for url in (
            "http://127.0.0.1:8080/",
            "http://10.0.0.5/",
            "http://192.168.0.1/admin",
            "http://169.254.169.254/latest/meta-data/",
            "file:///etc/passwd",
            "ftp://example.com/x",
        ):
            with self.subTest(url=url):
                allowed, reason = askcli._url_guard(url)
                self.assertFalse(allowed)
                self.assertTrue(reason)
        allowed, reason = askcli._url_guard("https://1.1.1.1/")
        self.assertTrue(allowed, reason)

    def test_page_text_drops_scripts_and_decodes_entities(self):
        page = ("<html><head><title>제목</title><script>alert('x')</script>"
                "<style>p{color:red}</style></head><body><h1>본문 제목</h1>"
                "<p>본문 &amp; 내용</p><p>둘째 줄</p></body></html>")
        text = askcli.extract_page_text(page)
        self.assertIn("본문 제목", text)
        self.assertIn("본문 & 내용", text)
        self.assertIn("둘째 줄", text)
        self.assertNotIn("alert", text)
        self.assertNotIn("color:red", text)

    def test_ddg_html_results_are_parsed(self):
        page = ('<div class="result"><a rel="nofollow" class="result__a" '
                'href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.com%2Fdoc&amp;rut=abc">'
                'Example <b>Doc</b></a>'
                '<a class="result__snippet" href="#">A short <b>snippet</b> here.</a></div>')
        parser = askcli._DdgResultParser()
        parser.feed(page)
        parser.close()
        self.assertEqual(parser.results, [{
            "title": "Example Doc", "url": "https://example.com/doc",
            "snippet": "A short snippet here.", "source": "DuckDuckGo",
        }])
        # DuckDuckGo's own links are not results.
        self.assertEqual(askcli._ddg_target("https://duckduckgo.com/y.js?ad=1"), "")

    def test_christmas_dates(self):
        self.assertTrue(askcli.is_christmas_season(datetime(2026, 12, 1)))
        self.assertTrue(askcli.is_christmas_season(datetime(2026, 12, 25)))
        self.assertFalse(askcli.is_christmas_season(datetime(2026, 12, 27)))
        self.assertFalse(askcli.is_christmas_season(datetime(2026, 7, 25)))
        self.assertEqual(askcli.christmas_days_left(datetime(2026, 12, 20)), 5)
        self.assertEqual(askcli.christmas_days_left(datetime(2026, 12, 25)), 0)
        self.assertEqual(askcli.christmas_days_left(datetime(2026, 12, 26)), -1)


class WebToolTests(ServerCase):
    """ask -w: the model asks for a tool, ask runs it, the answer comes back."""

    def test_fetch_tool_refuses_private_pages_but_still_answers(self):
        self.write_config()
        result = self.run_ask("MODE:TOOLFETCH", "-w")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("페이지를 가져오지 못했어", result.stdout)
        posts = self.posts()
        self.assertEqual(len(posts), 2, "the tool result must be sent back once")
        self.assertIn("web_search", posts[0]["payload"]["messages"][0]["content"])
        tool_messages = [m for m in posts[1]["payload"]["messages"]
                         if "[fetch_url 결과" in str(m.get("content"))]
        self.assertEqual(len(tool_messages), 1)
        self.assertIn("내부·사설 주소", tool_messages[0]["content"])

    def test_search_tool_results_are_sent_back(self):
        config = {
            "provider": "custom", "endpoint": self.endpoint(), "model": "test-model",
            "api_key": "test-key", "keys": {"custom": "test-key"},
        }
        found = [{"title": "테스트 문서", "url": "https://example.com/doc",
                  "snippet": "요약", "source": "mock"}]
        original = askcli.web_search
        askcli.web_search = lambda query, limit=5: found
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                answer, _usage, used = askcli.tool_answer("MODE:TOOLSEARCH", config)
        finally:
            askcli.web_search = original
        self.assertEqual(answer, "검색 결과로 답한 최종 답변")
        self.assertEqual(len(used), 1)
        self.assertIn("🌐 웹 검색", out.getvalue())
        posts = self.posts()
        self.assertEqual(len(posts), 2)
        self.assertIn("https://example.com/doc",
                      json.dumps(posts[1]["payload"], ensure_ascii=False))

    def test_tool_budget_ends_the_answer(self):
        self.write_config()
        result = self.run_ask("MODE:TOOLONLY", "-w")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("도구 호출 한도", result.stdout)
        self.assertEqual(len(self.posts()), askcli.MAX_TOOL_ROUNDS + 1)

    def test_search_flag_without_words_prints_help_only(self):
        result = self.run_ask("-q")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("usage:", result.stdout)
        self.assertEqual(self.posts(), [])


class WebChatTests(ServerCase):

    def test_chat_web_help_and_empty_arguments(self):
        self.write_config()
        result = self.run_ask("chat", stdin="/web\n/search\n/fetch\n/exit\n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("웹 검색·툴 실행 모드: 꺼짐", result.stdout)
        self.assertIn("검색어를 함께 입력하세요", result.stdout)
        self.assertIn("주소를 함께 입력하세요", result.stdout)
        self.assertEqual(self.posts(), [])

    def test_chat_web_on_uses_tools_and_persists(self):
        self.write_config()
        result = self.run_ask("chat", stdin="/web on\nMODE:TOOLFETCH\n/exit\n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("웹 검색·툴 실행 모드 켜짐", result.stdout)
        self.assertIn("페이지를 가져오지 못했어", result.stdout)
        self.assertEqual(len(self.posts()), 2)
        saved = json.loads((Path(self.home) / "config.json").read_text(encoding="utf-8"))
        self.assertTrue(saved.get("web_tools"))

    def test_chat_fetch_refuses_a_private_url(self):
        self.write_config()
        result = self.run_ask("chat", stdin="/fetch http://127.0.0.1:1/\n/exit\n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("내부·사설 주소", result.stdout)


class ChristmasTests(ServerCase):

    def test_christmas_flag_is_key_free_and_needs_no_config(self):
        # self.home has no config.json: the egg must not ask for one.
        result = self.run_ask("--christmas")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Merry Christmas", result.stdout)
        self.assertIn("🎄", result.stdout)
        self.assertIn("ask-cli v" + askcli.VERSION, result.stdout)
        self.assertNotIn("\x1b", result.stdout, "piped output must stay escape-free")
        self.assertEqual(self.posts(), [])

    def test_bare_xmas_word_is_the_egg(self):
        result = self.run_ask("xmas")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Merry Christmas", result.stdout)
        self.assertEqual(self.posts(), [])


class ReleaseIntegrityTests(unittest.TestCase):
    """The release files must agree with the code that ships."""

    def test_version_is_this_release(self):
        self.assertEqual(askcli.VERSION, "1.4.0")

    def test_published_checksum_matches_ask_py(self):
        digest = hashlib.sha256((ROOT / "ask.py").read_bytes()).hexdigest()
        published = (ROOT / "ask.py.sha256").read_text(encoding="utf-8").split()[0]
        self.assertEqual(digest, published, "install.sh refuses a mismatched ask.py")

    def test_docs_carry_this_version(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn(f"version-{askcli.VERSION}", readme)
        self.assertIn(f"[{askcli.VERSION}]", changelog)


class InstallTests(unittest.TestCase):
    """install.sh must read the checksum without awk (audit M5)."""

    # Everything install.sh touches, minus awk/gawk/mawk on purpose.
    TOOLS = (
        "bash", "sh", "cat", "chmod", "cp", "cut", "date", "dirname", "env",
        "grep", "head", "ls", "mkdir", "mv", "python3", "rm", "sed", "shasum",
        "sha256sum", "test", "touch", "tr", "uname", "basename",
    )

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="askcli-install-")
        self.bin = Path(self.tmp) / "bin"
        self.bin.mkdir()
        for tool in self.TOOLS:
            found = shutil.which(tool)
            if found:
                os.symlink(found, self.bin / tool)
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_install_succeeds_without_awk(self):
        target = Path(self.tmp) / "target"
        env = {
            "PATH": str(self.bin),
            "HOME": self.tmp,
            "ASK_INSTALL_DIR": str(target),
            "ASK_INSTALL_SRC": str(ROOT / "ask.py"),
            "SHELL": str(self.bin / "bash"),
        }
        self.assertFalse((self.bin / "awk").exists())
        result = subprocess.run(
            [str(self.bin / "bash"), str(ROOT / "install.sh")],
            capture_output=True, text=True, env=env, timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("awk: command not found", result.stdout + result.stderr)
        self.assertIn("체크섬 확인 완료", result.stdout)
        self.assertTrue((target / "ask").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
