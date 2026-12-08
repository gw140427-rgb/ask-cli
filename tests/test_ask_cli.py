#!/usr/bin/env python3
"""ask-cli regression suite (standard library only).

Everything runs against the mock HTTP server in ``mock_server.py`` — no API
key, no network, no real shell command is executed.

    python3 -m unittest discover -s tests -v
    python3 tests/test_ask_cli.py            # same thing

The suites cover the v1.3.7 sweep: redirects that must keep the POST body,
the dangerous-command guard, gateway error bodies, the NeoOS provider, ANSI
filtering, model migrations and the installer's awk-free checksum step.
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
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
        }
        for key, replacement in expected.items():
            with self.subTest(model=key):
                self.assertEqual(askcli.OLD_MODELS.get(key), replacement)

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

    def run_ask(self, *args, stdin=""):
        env = {k: v for k, v in os.environ.items() if not k.endswith(("_API_KEY", "_TOKEN"))}
        env["ASK_HOME"] = self.home
        env["NO_COLOR"] = "1"
        for name in ("ASK_API_KEY", "GROQ_API_KEY", "NEOOS_TOKEN"):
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
