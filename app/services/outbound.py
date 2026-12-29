import os
import smtplib
import time
from datetime import UTC, datetime
from email.message import EmailMessage

from app.db.database import connect, log_step


def enqueue_reply(email_id, reply=None):
    with connect() as db:
        inbound = db.execute(
            "SELECT * FROM inbound_emails WHERE id = ?", (email_id,)
        ).fetchone()
        if inbound is None:
            raise KeyError("Inbound email not found")
        if inbound["status"] != "pending_review":
            raise ValueError("Reply is not pending review")
        body = reply if reply is not None else inbound["suggested_reply"]
        cursor = db.execute(
            "INSERT INTO email_queue(recipient, subject, body, scheduled_at, created_at) VALUES (?, ?, ?, ?, ?)",
            (
                inbound["sender"],
                f"Re: {inbound['subject']}",
                body,
                datetime.now(UTC).isoformat(),
                datetime.now(UTC).isoformat(),
            ),
        )
        db.execute(
            "UPDATE inbound_emails SET status = 'approved' WHERE id = ?", (email_id,)
        )
        return {"queue_id": cursor.lastrowid, "status": "pending"}


def generate_campaign_queue():
    from pathlib import Path

    with connect() as db:
        campaigns = db.execute("SELECT * FROM campaigns ORDER BY id").fetchall()
        contacts = db.execute("SELECT * FROM contacts ORDER BY id").fetchall()
        added = 0
        for campaign in campaigns:
            template_path = (
                Path(__file__).parents[1] / "templates" / f"{campaign['template']}.txt"
            )
            template_row = db.execute(
                "SELECT body FROM templates WHERE name = ?", (campaign["template"],)
            ).fetchone()
            body_template = (
                template_row["body"]
                if template_row
                else (
                    template_path.read_text(encoding="utf-8")
                    if template_path.exists()
                    else ""
                )
            )
            for contact in contacts:
                if (
                    campaign["department"]
                    and campaign["department"] != contact["department"]
                ):
                    continue
                body = body_template.format(
                    name=contact["name"],
                    event=campaign["event"],
                    date=campaign["scheduled_at"],
                    department=contact["department"],
                )
                scheduled = campaign["scheduled_at"] or datetime.now(UTC).isoformat()
                db.execute(
                    "INSERT INTO email_queue(contact_id, recipient, subject, body, scheduled_at, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        contact["id"],
                        contact["email"],
                        campaign["subject"],
                        body,
                        scheduled,
                        datetime.now(UTC).isoformat(),
                    ),
                )
                added += 1
    return {"queued": added}


def _send(receiver, subject, body, dry_run):
    if dry_run or os.getenv("DRY_RUN", "true").lower() == "true":
        return "pending", None, 0
    email, password = os.getenv("GMAIL_ADDRESS"), os.getenv("GMAIL_APP_PASSWORD")
    if not email or not password:
        return "failed", "Gmail credentials are not configured", 0
    for attempt in range(3):
        try:
            message = EmailMessage()
            message["Subject"], message["From"], message["To"] = (
                subject,
                email,
                receiver,
            )
            message.set_content(body)
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as smtp:
                smtp.login(email, password)
                smtp.send_message(message)
            return "sent", None, attempt + 1
        except Exception as error:  # noqa: BLE001 - SMTP libraries raise different errors
            if attempt == 2:
                return "failed", type(error).__name__, attempt + 1
            time.sleep(2**attempt)


def process_queue(dry_run=False):
    started = time.monotonic()
    now = datetime.now(UTC).isoformat()
    with connect() as db:
        rows = db.execute(
            "SELECT * FROM email_queue WHERE status = 'pending' AND scheduled_at <= ? ORDER BY id",
            (now,),
        ).fetchall()
    failures = []
    for row in rows:
        status, error, attempts = _send(
            row["recipient"], row["subject"], row["body"], dry_run
        )
        with connect() as db:
            db.execute(
                "UPDATE email_queue SET status = ?, retry_count = retry_count + ?, sent_at = ?, error = ? WHERE id = ?",
                (
                    status,
                    max(0, attempts - 1),
                    datetime.now(UTC).isoformat() if status == "sent" else None,
                    error,
                    row["id"],
                ),
            )
        if error:
            failures.append({"id": row["id"], "error": error})
        log_step(
            "outbound.send", "dry_run" if status == "pending" else status, 0, error
        )
    log_step(
        "outbound.process_queue",
        "success" if not failures else "partial_failure",
        time.monotonic() - started,
    )
    return {
        "processed": len(rows),
        "failed": failures,
        "dry_run": dry_run or os.getenv("DRY_RUN", "true").lower() == "true",
    }
