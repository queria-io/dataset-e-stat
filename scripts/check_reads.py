"""週次監視だけの読み直し。解析と通知は再試行の外に置く。"""

import email.utils
import http.client
import math
import os
import random
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


def retry_delay(error: Exception) -> int | None:
    if isinstance(error, urllib.error.HTTPError):
        if error.code not in (429, 500, 502, 503, 504):
            return None
        value = error.headers.get("Retry-After") if error.headers else None
        if value is not None:
            try:
                wait = int(value) if value.isascii() and value.isdecimal() else math.ceil(
                    email.utils.parsedate_to_datetime(value).timestamp() - time.time()
                )
            except (TypeError, ValueError, OverflowError, OSError):
                return None
            if wait > 60:
                return None
            return max(5, wait) + random.randint(0, 3)
        return (30 if error.code == 429 else 5) + random.randint(0, 3)
    cause = error.reason if isinstance(error, urllib.error.URLError) else error
    if isinstance(cause, (TimeoutError, ConnectionResetError, http.client.IncompleteRead, http.client.RemoteDisconnected)):
        return 5 + random.randint(0, 3)
    return None


def _read(url: str, timeout: int) -> bytes:
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return response.read()


class CheckReads:
    def __init__(self, seconds: int):
        self.until = time.monotonic() + seconds if seconds else 0
        self.retried: set[str] = set()
        self.paused = False
        self.recovered = 0

    def read(self, url: str) -> bytes:
        if self.paused:
            raise RuntimeError("一時停止中のため未確認")
        try:
            return _read(url, 120)
        except (OSError, http.client.HTTPException) as error:
            if isinstance(error, urllib.error.HTTPError):
                error.close()
            if not self.until:
                raise
            # 429・503 で再試行できない場合には、残りのページも未確認として止める。
            limited = isinstance(error, urllib.error.HTTPError) and error.code in (429, 503)
            delay = retry_delay(error)
            if (url in self.retried or len(self.retried) >= 2 or delay is None
                    or time.monotonic() + delay + 30 > self.until):
                self.paused = limited
                raise
            print(f"更新確認: {type(error).__name__} のため {delay} 秒後に同じページを1回読み直す", file=sys.stderr)
            time.sleep(delay)
            if time.monotonic() + 30 > self.until:
                self.paused = limited
                raise
            self.retried.add(url)
            try:
                data = _read(url, 30)
            except (OSError, http.client.HTTPException) as retry_error:
                self.paused = limited
                if isinstance(retry_error, urllib.error.HTTPError):
                    retry_error.close()
                    self.paused |= retry_error.code in (429, 503)
                raise
            self.recovered += 1
            return data

    def finish(self) -> None:
        # 全グループの検査と通常の通知まで成功した場合だけ呼ぶ。
        if self.recovered and os.environ.get("GITHUB_OUTPUT"):
            with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
                output.write("recovered=true\n")
            print(f"更新確認: {self.recovered} ページを読み直して完了")


def scheduled(seconds: int) -> CheckReads:
    enabled = (
        os.environ.get("ESTAT_CHECK_RECOVERY") == "enabled"
        and os.environ.get("GITHUB_EVENT_NAME") == "schedule"
        and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
        and os.environ.get("GITHUB_REF") == "refs/heads/main"
    )
    return CheckReads(seconds if enabled else 0)


reads = CheckReads(0)
