"""
Mocked mail sender: same shape as a real SMTP/Outlook send (one call per
recipient, a pause between batches so the mail server doesn't throttle
or flag the sending account) but it only appends to a local log.
"""

import time


class MockMailSender:
    def __init__(self, batch_size: int = 50, pause_seconds: float = 0.0):
        self.batch_size = batch_size
        self.pause_seconds = pause_seconds
        self.sent_log = []

    def send(self, to_email: str, subject: str, html_body: str) -> None:
        self.sent_log.append({"to": to_email, "subject": subject})

    def send_batch(self, recipients: list, subject: str, html_body: str) -> int:
        """Sends to every recipient, pausing between batches. Returns count sent."""
        sent = 0
        for i, email in enumerate(recipients, start=1):
            self.send(email, subject, html_body)
            sent += 1
            if i % self.batch_size == 0 and i < len(recipients):
                time.sleep(self.pause_seconds)
        return sent
