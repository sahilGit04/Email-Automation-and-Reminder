from app.db.database import connect
from app.services.outbound import enqueue_reply


def test_approved_reply_is_queued_once():
    with connect() as db:
        cursor = db.execute("""INSERT INTO inbound_emails(message_id, sender, subject, category, priority,
          summary, suggested_reply, status, created_at) VALUES ('mid', 'person@example.org', 'Hello',
          'question', 'low', 'Asks a question', 'Thanks!', 'pending_review', '2026-01-01')""")
        email_id = cursor.lastrowid
    queued = enqueue_reply(email_id, "Edited reply")
    with connect() as db:
        row = db.execute(
            "SELECT recipient, subject, body, status FROM email_queue"
        ).fetchone()
        inbound = db.execute(
            "SELECT status FROM inbound_emails WHERE id = ?", (email_id,)
        ).fetchone()
    assert queued["status"] == "pending"
    assert tuple(row) == ("person@example.org", "Re: Hello", "Edited reply", "pending")
    assert inbound["status"] == "approved"
