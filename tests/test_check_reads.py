"""実際の取得・通知を使わず、更新確認の失敗を再現する。"""

import http.client
import io
import json
import os
import ssl
import tempfile
import unittest
import urllib.error
from datetime import date
from pathlib import Path
from unittest.mock import MagicMock, patch

from scripts import check_local_updates as local
from scripts import check_new_tables as new
from scripts import check_reads as reads


def response(status=0, rows=None, next_key=None):
    result = {"RESULT": {"STATUS": status, "ERROR_MSG": "invalid"}}
    if rows is not None:
        result["DATALIST_INF"] = {"TABLE_INF": rows, "RESULT_INF": {"NEXT_KEY": next_key}}
    return io.BytesIO(json.dumps({"GET_STATS_LIST": result}).encode())


def error(code, after=None):
    return urllib.error.HTTPError("https://example.org", code, "error",
                                  {"Retry-After": after} if after else {}, None)


class RecoveryTest(unittest.TestCase):
    def setUp(self):
        env = {"GITHUB_EVENT_NAME": "schedule", "GITHUB_RUN_ATTEMPT": "1", "GITHUB_REF": "refs/heads/main",
               "ESTAT_CHECK_RECOVERY": "enabled", "ESTAT_API_KEY": "dummy"}
        self.enterContext(patch.dict(os.environ, env, clear=True))
        self.enterContext(patch.object(reads, "reads", reads.scheduled(300)))
        self.sleep = self.enterContext(patch("time.sleep"))
        self.get = self.enterContext(patch("urllib.request.urlopen"))
        self.notify = self.enterContext(patch("subprocess.run"))

    def test_retry_only_the_interrupted_page(self):
        interrupted = MagicMock()
        interrupted.__enter__.return_value.read.side_effect = http.client.IncompleteRead(b"{")
        self.get.side_effect = [response(0, {"@id": "a"}, 2), interrupted, response(0, {"@id": "b"})]
        rows = new.tables("dummy", "xx", 1, date(2026, 11, 3), date(2026, 11, 9))
        self.assertEqual(rows, [{"@id": "a"}, {"@id": "b"}])
        first, second, retry = self.get.call_args_list
        self.assertNotEqual(first.args, second.args)
        self.assertEqual(second.args, retry.args)
        self.assertIn("updatedDate=20261103-20261109", retry.args[0])
        self.assertIn("startPosition=2", retry.args[0])
        self.assertEqual(retry.kwargs["timeout"], 30)
        self.notify.assert_not_called()

    def test_non_retryable(self):
        for exc in [error(401), error(403), error(404), error(422), error(501),
                    urllib.error.URLError(ssl.SSLCertVerificationError()), MemoryError(), KeyboardInterrupt()]:
            self.get.side_effect = exc
            with self.assertRaises(type(exc)):
                reads.reads.read("x")
        self.sleep.assert_not_called()
        self.assertEqual(self.get.call_count, 8)

    def test_retry_after(self):
        self.get.side_effect = [error(429, "44"), response(1)]
        self.assertEqual(new.tables("dummy", "xx", 1), [])
        self.assertGreaterEqual(self.sleep.call_args.args[0], 44)
        with patch("time.time", return_value=0):
            self.assertGreaterEqual(reads.retry_delay(error(503, "Thu, 01 Jan 1970 00:00:55 GMT")), 55)

    def test_stop_on_long_retry_after(self):
        self.get.side_effect = error(429, "600")
        with self.assertRaises(urllib.error.HTTPError):
            reads.reads.read("x")
        with self.assertRaises(RuntimeError):
            reads.reads.read("y")
        self.get.assert_called_once()
        self.sleep.assert_not_called()

    def test_budget(self):
        self.get.side_effect = TimeoutError()
        for path in ["a", "a", "b", "c"]:
            with self.assertRaises(TimeoutError):
                reads.reads.read(path)
        self.assertEqual(self.get.call_count, 6)
        self.assertEqual(self.sleep.call_count, 2)
        with self.assertRaises(TimeoutError):
            reads.CheckReads(30).read("x")
        self.assertEqual(self.get.call_count, 7)

    def test_disabled_or_rerun(self):
        for field, value in [("ESTAT_CHECK_RECOVERY", ""), ("GITHUB_EVENT_NAME", "workflow_dispatch"),
                             ("GITHUB_RUN_ATTEMPT", "2"), ("GITHUB_REF", "refs/heads/dev")]:
            with patch.dict(os.environ, {field: value}):
                self.get.side_effect = TimeoutError()
                with self.assertRaises(TimeoutError):
                    reads.scheduled(300).read("x")
        self.sleep.assert_not_called()
        self.assertEqual(self.get.call_count, 4)

    def test_invalid_response_does_not_recover(self):
        for bad in (response(0), response(2, []), response(400), io.BytesIO(b"<html>")):
            self.get.side_effect = [ConnectionResetError(), bad]
            with patch.object(reads, "reads", reads.scheduled(300)), self.assertRaises((RuntimeError, ValueError)):
                new.tables("dummy", "xx", 1)
        self.assertEqual(self.get.call_count, 8)

    def test_notification_not_retried_and_marker_only_on_complete_scan(self):
        group = {"tables": [{"name": "example", "stats_data_id": "id", "updated_date": "2020-01-01"}]}
        config = {"groups": {"test": group}}
        table = {"RESULT": {"STATUS": 0}, "STATISTICAL_DATA": {"TABLE_INF": {"UPDATED_DATE": "2026-01-01"}}}
        data = json.dumps({"GET_STATS_DATA": table}).encode()
        with tempfile.TemporaryDirectory() as root, patch.object(local.yaml, "safe_load", return_value=config), \
                patch.object(local, "open_issue_exists", return_value=False), patch.object(local, "issue_body", return_value="ok"), \
                patch("sys.argv", ["check_local_updates.py"]):
            output = Path(root) / "output"
            os.environ["GITHUB_OUTPUT"] = str(output)
            self.get.side_effect = [urllib.error.URLError(TimeoutError()), io.BytesIO(data)]
            self.notify.side_effect = TimeoutError()
            with self.assertRaises(TimeoutError):
                local.main()
            self.notify.assert_called_once()
            self.assertFalse(output.exists())
            self.notify.reset_mock()
            self.get.side_effect = [error(502), io.BytesIO(data)]
            with patch("sys.argv", ["check_local_updates.py", "--dry-run"]):
                local.main()
            self.notify.assert_not_called()
            self.assertEqual(output.read_text(), "recovered=true\n")
            output.unlink()
            self.get.side_effect = [error(500), io.BytesIO(data), error(403)]
            config["groups"]["other"] = group
            with patch("sys.argv", ["check_local_updates.py", "--dry-run"]), self.assertRaises(SystemExit):
                local.main()
            self.assertFalse(output.exists())

    def test_another_rate_limit_stops_remaining_reads(self):
        self.get.side_effect = [error(503), error(429, "600")]
        with self.assertRaises(urllib.error.HTTPError):
            reads.reads.read("a")
        with self.assertRaises(RuntimeError):
            reads.reads.read("b")
        self.assertEqual(self.get.call_count, 2)

    def test_cannot_erase_first_page_after_timeout(self):
        self.get.side_effect = [response(0, {"@id": "x"}, 2), TimeoutError(), response(1)]
        with self.assertRaises(RuntimeError):
            new.tables("dummy", "xx", 1)
        self.assertEqual(self.get.call_count, 3)

    def test_retry_after_expired_budget(self):
        job = reads.CheckReads(300)
        self.get.side_effect = TimeoutError()
        with patch("time.monotonic", side_effect=[job.until - 100, job.until - 1]):
            with self.assertRaises(TimeoutError):
                job.read("x")
        self.get.assert_called_once()
