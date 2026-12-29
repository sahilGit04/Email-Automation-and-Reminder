from app.db.database import connect
from app.services import inbound


def test_duplicate_message_id_creates_one_record(monkeypatch):
    class Meeting:
        def model_dump(self):
            return {}

    class Result:
        category, priority, summary, meeting = "other", "low", "FYI", Meeting()

    monkeypatch.setattr(inbound.gemini, "classify_email", lambda _text: Result())
    first = inbound.classify_email("a@example.org", "Hi", "text", "same-id")
    second = inbound.classify_email("a@example.org", "Hi", "text", "same-id")
    with connect() as db:
        count = db.execute("SELECT COUNT(*) FROM inbound_emails").fetchone()[0]
    assert first["duplicate"] is False
    assert second["duplicate"] is True
    assert count == 1
