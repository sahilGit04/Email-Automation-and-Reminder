from app.db.database import connect
from app.services import outbound


def test_smtp_retries_three_times_and_marks_failed(monkeypatch):
    monkeypatch.setenv("DRY_RUN", "false")
    monkeypatch.setenv("GMAIL_ADDRESS", "sender@example.org")
    monkeypatch.setenv("GMAIL_APP_PASSWORD", "fake-password")
    calls = []

    class BrokenSMTP:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def login(self, *_args):
            pass

        def send_message(self, _message):
            calls.append(1)
            raise OSError("test failure")

    monkeypatch.setattr(outbound.smtplib, "SMTP_SSL", BrokenSMTP)
    monkeypatch.setattr(outbound.time, "sleep", lambda _seconds: None)
    with connect() as db:
        db.execute(
            "INSERT INTO email_queue(recipient, subject, body, scheduled_at, created_at) VALUES (?, ?, ?, ?, ?)",
            (
                "to@example.org",
                "Subject",
                "Body",
                "2000-01-01T00:00:00+00:00",
                "2000-01-01T00:00:00+00:00",
            ),
        )
    result = outbound.process_queue()
    with connect() as db:
        row = db.execute("SELECT status, retry_count FROM email_queue").fetchone()
    assert len(calls) == 3
    assert result["failed"]
    assert (row["status"], row["retry_count"]) == ("failed", 2)
