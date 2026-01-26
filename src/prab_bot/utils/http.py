from __future__ import annotations
import time
import requests


class HttpClient:
    def __init__(self, user_agent: str, timeout_seconds: float = 25.0, sleep_seconds: float = 0.8):
        self.user_agent = user_agent
        self.timeout_seconds = timeout_seconds
        self.sleep_seconds = sleep_seconds
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": user_agent})

    def get(self, url: str) -> requests.Response:
        resp = self.session.get(url, timeout=self.timeout_seconds)
        resp.raise_for_status()
        time.sleep(self.sleep_seconds)
        return resp
