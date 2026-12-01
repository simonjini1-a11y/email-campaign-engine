"""
Tracks recipients who opted out (or bounced hard) so a later campaign never
emails them again, across every brand that shares this engine.
"""

from pathlib import Path


class Blacklist:
    def __init__(self, path: str = "blacklist.txt"):
        self._path = Path(path)
        self._emails = self._load()

    def _load(self) -> set:
        if not self._path.exists():
            return set()
        return {
            line.strip().lower()
            for line in self._path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        }

    def is_blocked(self, email: str) -> bool:
        return email.strip().lower() in self._emails

    def add(self, email: str, reason: str = "unsubscribed") -> None:
        key = email.strip().lower()
        if key in self._emails:
            return
        self._emails.add(key)
        with self._path.open("a", encoding="utf-8") as f:
            f.write(f"{key}\n")

    def filter_recipients(self, emails: list) -> list:
        """Returns only the emails that are NOT blacklisted, preserving order."""
        return [e for e in emails if not self.is_blocked(e)]
