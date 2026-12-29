import os
import time
from datetime import UTC, datetime

from app.ai import gemini
from app.db.database import connect, log_step


def classify_email(sender, subject, body, message_id):
    started = time.monotonic()
    dry_run = os.getenv("DRY_RUN", "true").lower() == "true"
    with connect() as db:
        existing = db.execute(
            "SELECT * FROM inbound_emails WHERE message_id = ?", (message_id,)
        ).fetchone()
        if existing:
            return {
                "id": existing["id"],
                "message_id": message_id,
                "category": existing["category"],
                "priority": existing["priority"],
                "summary": existing["summary"],
                "meeting": {
                    "proposed_date": existing["proposed_date"],
                    "proposed_time": existing["proposed_time"],
                    "duration": existing["duration"],
                    "location": existing["location"],
                },
                "duplicate": True,
                "dry_run": dry_run,
            }
    try:
        result = gemini.classify_email(f"From: {sender}\nSubject: {subject}\n\n{body}")
        category, priority, summary = result.category, result.priority, result.summary
        meeting = result.meeting.model_dump()
        status, err = "classified", None
    except Exception as error:  # noqa: BLE001 - failed classification must go to review
        category, priority, summary = (
            "needs_review",
            "medium",
            "Automatic classification failed; review this email.",
        )
        meeting, status, err = {}, "needs_review", str(error)
    now = datetime.now(UTC).isoformat()
    try:
        with connect() as db:
            cursor = db.execute(
                """INSERT INTO inbound_emails
                (message_id, sender, subject, body, category, priority, summary, proposed_date,
                 proposed_time, duration, location, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    message_id,
                    sender,
                    subject,
                    body[:20000],
                    category,
                    priority,
                    summary,
                    meeting.get("proposed_date"),
                    meeting.get("proposed_time"),
                    meeting.get("duration"),
                    meeting.get("location"),
                    status,
                    now,
                ),
            )
            item_id = cursor.lastrowid
    except Exception:
        with connect() as db:
            existing = db.execute(
                "SELECT * FROM inbound_emails WHERE message_id = ?", (message_id,)
            ).fetchone()
            if existing:
                return {
                    "id": existing["id"],
                    "message_id": message_id,
                    "category": existing["category"],
                    "priority": existing["priority"],
                    "summary": existing["summary"],
                    "meeting": meeting,
                    "duplicate": True,
                    "dry_run": dry_run,
                }
        raise
    log_step(
        "inbound.classify",
        "needs_review" if err else "success",
        time.monotonic() - started,
        err,
    )
    return {
        "id": item_id,
        "message_id": message_id,
        "category": category,
        "priority": priority,
        "summary": summary,
        "meeting": meeting,
        "duplicate": False,
        "dry_run": dry_run,
    }


def create_draft(email_id):
    with connect() as db:
        row = db.execute(
            "SELECT * FROM inbound_emails WHERE id = ?", (email_id,)
        ).fetchone()
    if row is None:
        raise KeyError("Inbound email not found")
    try:
        draft = gemini.draft_reply(
            f"From: {row['sender']}\nSubject: {row['subject']}\n\n{row['body']}"
        ).suggested_reply
    except Exception as error:
        log_step("inbound.draft_reply", "error", 0, type(error).__name__)
        raise RuntimeError(
            "Could not draft a reply; email remains available for review"
        ) from error
    with connect() as db:
        db.execute(
            "UPDATE inbound_emails SET suggested_reply = ?, status = 'pending_review' WHERE id = ?",
            (draft, email_id),
        )
    log_step("inbound.draft_reply", "success")
    return {"id": email_id, "suggested_reply": draft, "status": "pending_review"}


def summarize_thread(messages):
    text = "\n\n".join(
        f"From: {item.sender}\nSubject: {item.subject}\n{item.body}"
        for item in messages
    )
    result = gemini.summarize_thread(text[: gemini.MAX_BODY_CHARS])
    return result.model_dump()
