import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone

TOOL = Path(__file__).resolve().parents[1] / "tools/system_monitor/ai-usage/ai-usage.py"
CLAUDE = {"result": """Current session: 42% used · resets Feb 8, 2032, 9:15am (Asia/Tokyo)
Current week (all models): 80% used · resets Feb 9, 2032, 10pm (UTC)
Current week (Extra): 9% used
private-marker"""}
CODEX = {"id": 2, "result": {"accountId": "private-marker", "rateLimits": {
    "primary": {"windowDurationMins": 300, "usedPercent": 55, "resetsAt": 86400},
    "secondary": {"windowDurationMins": 10080, "usedPercent": 66},
}}}
AGY = {"command": {"data": {"groups": [
    {"name": "Gemini Models", "buckets": [{"window": "weekly", "remaining_fraction": .74528,
                                          "reset_time": "2032-02-08T18:00:00Z"}]},
    {"name": "Claude and GPT models", "buckets": [{"window": "5h", "remaining_fraction": 1}]},
]}}}
RPC = """
requests = [json.loads(sys.stdin.readline()) for _ in range(3)]
assert [r["method"] for r in requests] == ["initialize", "initialized", "account/rateLimits/read"]
assert requests[0]["id"] == 1 and requests[2]["id"] == 2
assert not select.select([sys.stdin], [], [], .01)[0]
print('{"method":"notice"}')
"""


class UsageTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.env = {"HOME": tmp.name, "PATH": tmp.name, "TZ": "Asia/Tokyo"}
        (self.home / "python3").symlink_to(sys.executable)
        (self.home / ".claude.json").write_text(
            '{"cachedUsageUtilization":{"utilization":{"five_hour":{"utilization":99}}}}')
        self.fake("claude", CLAUDE)
        self.fake("codex", CODEX, RPC)
        self.fake("agy", AGY)

    def fake(self, name: str, data: object, before: str = "") -> None:
        path = self.home / name
        path.write_text(f"#!{sys.executable}\nimport json, os, select, sys, time\n"
                        "print('private-marker', file=sys.stderr)\n"
                        f"{before}\nprint({json.dumps(data)!r}, flush=True)\n")
        path.chmod(0o700)

    def check_cli(self, code: int, *args: str, fast: bool = False) -> str:
        command = [str(TOOL), *args]
        if fast:
            command = [sys.executable, "-c",
                       "import runpy,sys; sys.argv.pop(0); f=runpy.run_path(sys.argv[0])['main']; "
                       "f.__globals__['TIMEOUT']=1; sys.exit(f())", *command]
        result = subprocess.run(command, env=self.env, cwd=self.home, capture_output=True,
                                text=True, timeout=5)
        self.assertEqual(result.returncode, code, result)
        self.assertNotIn("private-marker", result.stdout + result.stderr)
        if code != 2:
            self.assertEqual(result.stderr, "")
        return " ".join(result.stdout.split())

    def test_table(self) -> None:
        output = self.check_cli(0)
        for expected in ("Resets (JST)", "Claude 5h 42.0% 2032-02-08 09:15",
                         "Claude Weekly 80.0% 2032-02-10 07:00", "Weekly (Extra) 9.0% -",
                         "Codex 5h 55.0% 1970-01-02 09:00", "Codex Weekly 66.0% -",
                         "agy (Gemini Models) Weekly 25.5% 2032-02-09 03:00",
                         "agy (Claude and GPT models) 5h 0.0% -"):
            self.assertIn(expected, output)
        self.assertNotIn("99.0%", output)

    def test_year_rollover(self) -> None:
        parse = runpy.run_path(str(TOOL))["claude_date"]
        now = datetime(2031, 12, 29, tzinfo=timezone.utc)
        self.assertEqual(parse("Jan 2, 12am (UTC)", now), datetime(2032, 1, 2, tzinfo=timezone.utc))
        self.assertEqual(parse("Dec 31, 1:05pm (UTC)", now), datetime(2031, 12, 31, 13, 5, tzinfo=timezone.utc))
        for text, current, expected in (
            ("Dec 30, 8:40am (Asia/Tokyo)", "2026-12-29T23:41:00+00:00", "2026-12-30T08:40:00+09:00"),
            ("Dec 31, 11:59pm (UTC)", "2027-01-01T00:00:30+00:00", "2026-12-31T23:59:00+00:00"),
            ("Feb 29, 12pm (UTC)", "2031-12-31T00:00:00+00:00", "2032-02-29T12:00:00+00:00"),
        ):
            with self.subTest(text=text):
                self.assertEqual(parse(text, datetime.fromisoformat(current)).isoformat(), expected)

    def test_invalid_responses(self) -> None:
        for data in ({"result": "none"}, {"result": "Current session: 8% used resets bad"},
                     {"result": "Current session: 102% used"}, {}):
            self.fake("claude", data)
            output = self.check_cli(1)
            self.assertIn("Claude - - Invalid response", output)
            self.assertIn("Codex 5h 55.0%", output)
        self.fake("claude", CLAUDE)
        self.fake("agy", {}, "print('not-json')")
        self.assertIn("Claude 5h 42.0%", self.check_cli(1))

    def test_missing_and_failed(self) -> None:
        (self.home / "agy").unlink()
        self.fake("claude", {}, "sys.exit(3)")
        output = self.check_cli(1)
        self.assertIn("Not installed", output)
        self.assertIn("Request failed", output)
        self.assertIn("Codex Weekly", output)

    def test_rpc_error(self) -> None:
        self.fake("codex", {"id": 2, "error": "private-marker"}, RPC)
        self.assertIn("Codex - - Request failed", self.check_cli(1))

    def test_timeout(self) -> None:
        self.fake("codex", {}, RPC + "open('pid','w').write(str(os.getpid()))\ntime.sleep(30)")
        output = self.check_cli(1, fast=True)
        self.assertIn("Codex - - Timeout", output)
        self.assertIn("Claude 5h", output)
        with self.assertRaises(ProcessLookupError):
            os.kill(int((self.home / "pid").read_text()), 0)

    def test_arguments(self) -> None:
        self.assertIn("Usage", self.check_cli(0, "--help"))
        self.check_cli(2, "--json")
