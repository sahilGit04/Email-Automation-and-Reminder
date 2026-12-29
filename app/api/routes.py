import hmac
import os

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field

from app.db.database import (
    connect,
    export_csv_data,
    import_csv_data,
    log_step,
)
from app.services import inbound, outbound

router = APIRouter()


def require_api_key(x_api_key: str = Header(default="")):
    expected = os.getenv("API_KEY", "")
    if not expected or not hmac.compare_digest(x_api_key, expected):
        raise HTTPException(status_code=401, detail="Invalid API key")


class InboundRequest(BaseModel):
    sender: str
    subject: str
    body: str
    message_id: str


class DraftRequest(BaseModel):
    email_id: int


class Message(BaseModel):
    sender: str
    subject: str
    body: str


class ThreadRequest(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=30)


class ApproveRequest(BaseModel):
    reply: str | None = None


class ContactRequest(BaseModel):
    name: str
    email: str
    department: str = ""


@router.get("/health")
def health():
    with connect() as db:
        row = db.execute(
            "SELECT MAX(timestamp) AS last_success FROM processing_log WHERE status = 'success'"
        ).fetchone()
    return {"status": "ok", "last_successful_run": row["last_success"]}


@router.post("/inbound/classify", dependencies=[Depends(require_api_key)])
def classify(request: InboundRequest):
    return inbound.classify_email(
        request.sender, request.subject, request.body, request.message_id
    )


@router.post("/inbound/draft-reply", dependencies=[Depends(require_api_key)])
def draft(request: DraftRequest):
    try:
        return inbound.create_draft(request.email_id)
    except KeyError as error:
        raise HTTPException(404, str(error)) from error
    except RuntimeError as error:
        raise HTTPException(503, str(error)) from error


@router.post("/inbound/summarize-thread", dependencies=[Depends(require_api_key)])
def summarize(request: ThreadRequest):
    try:
        return inbound.summarize_thread(request.messages)
    except Exception as error:
        log_step("inbound.summarize_thread", "error", 0, type(error).__name__)
        raise HTTPException(503, "Could not summarize thread") from error


@router.post(
    "/inbound/replies/{email_id}/approve", dependencies=[Depends(require_api_key)]
)
def approve(email_id: int, request: ApproveRequest):
    try:
        return outbound.enqueue_reply(email_id, request.reply)
    except KeyError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(409, str(error)) from error


@router.get("/contacts", dependencies=[Depends(require_api_key)])
def contacts():
    with connect() as db:
        return [dict(row) for row in db.execute("SELECT * FROM contacts ORDER BY id")]


@router.post("/contacts", dependencies=[Depends(require_api_key)])
def add_contact(request: ContactRequest):
    with connect() as db:
        try:
            cursor = db.execute(
                "INSERT INTO contacts(name, email, department) VALUES (?, ?, ?)",
                (request.name, request.email, request.department),
            )
        except Exception as error:
            raise HTTPException(409, "Contact email already exists") from error
    return {"id": cursor.lastrowid, "name": request.name, "email": request.email}


@router.get("/campaigns", dependencies=[Depends(require_api_key)])
def campaigns():
    with connect() as db:
        return [dict(row) for row in db.execute("SELECT * FROM campaigns ORDER BY id")]


@router.post("/campaigns", dependencies=[Depends(require_api_key)])
def create_campaign(request: dict):
    with connect() as db:
        cursor = db.execute(
            "INSERT INTO campaigns(name, department, subject, template, event, scheduled_at) VALUES (?, ?, ?, ?, ?, ?)",
            (
                request.get("name", ""),
                request.get("department", ""),
                request.get("subject", ""),
                request.get("template", ""),
                request.get("event", ""),
                request.get("scheduled_at", ""),
            ),
        )
    return {"id": cursor.lastrowid}


@router.get("/queue", dependencies=[Depends(require_api_key)])
def queue():
    with connect() as db:
        return [
            dict(row)
            for row in db.execute(
                "SELECT id, recipient, subject, status, retry_count, scheduled_at, sent_at, error FROM email_queue ORDER BY id DESC"
            )
        ]


@router.post("/queue/process", dependencies=[Depends(require_api_key)])
def run_queue():
    return outbound.process_queue()


@router.post("/queue/generate", dependencies=[Depends(require_api_key)])
def generate_queue():
    return outbound.generate_campaign_queue()


@router.post("/queue/dry-run", dependencies=[Depends(require_api_key)])
def dry_run():
    return outbound.process_queue(dry_run=True)


@router.get("/inbound", dependencies=[Depends(require_api_key)])
def inbox():
    with connect() as db:
        return [
            dict(row)
            for row in db.execute(
                "SELECT id, message_id, sender, subject, category, priority, summary, suggested_reply, status, created_at FROM inbound_emails ORDER BY id DESC"
            )
        ]


@router.patch("/inbound/{email_id}/reply", dependencies=[Depends(require_api_key)])
def edit_reply(email_id: int, request: ApproveRequest):
    if not request.reply:
        raise HTTPException(400, "Reply cannot be empty")
    with connect() as db:
        result = db.execute(
            "UPDATE inbound_emails SET suggested_reply = ?, status = 'pending_review' WHERE id = ?",
            (request.reply, email_id),
        )
        if not result.rowcount:
            raise HTTPException(404, "Inbound email not found")
    return {"id": email_id, "status": "pending_review"}


@router.post("/inbound/{email_id}/reject", dependencies=[Depends(require_api_key)])
def reject(email_id: int):
    with connect() as db:
        result = db.execute(
            "UPDATE inbound_emails SET status = 'rejected' WHERE id = ?", (email_id,)
        )
        if not result.rowcount:
            raise HTTPException(404, "Inbound email not found")
    return {"id": email_id, "status": "rejected"}


@router.get("/logs", dependencies=[Depends(require_api_key)])
def logs():
    with connect() as db:
        return [
            dict(row)
            for row in db.execute(
                "SELECT timestamp, step, status, duration, error FROM processing_log ORDER BY id DESC LIMIT 500"
            )
        ]


@router.get("/analytics", dependencies=[Depends(require_api_key)])
def analytics():
    with connect() as db:
        return {
            "queue": dict(
                db.execute(
                    "SELECT COUNT(*) AS total, SUM(status='sent') AS sent, SUM(status='failed') AS failed, SUM(status='pending') AS pending FROM email_queue"
                ).fetchone()
            ),
            "categories": [
                dict(row)
                for row in db.execute(
                    "SELECT category, COUNT(*) AS count FROM inbound_emails GROUP BY category"
                )
            ],
            "daily": [
                dict(row)
                for row in db.execute(
                    "SELECT substr(created_at, 1, 10) AS day, COUNT(*) AS count FROM inbound_emails GROUP BY day ORDER BY day"
                )
            ],
            "inbound_count": db.execute(
                "SELECT COUNT(*) FROM inbound_emails"
            ).fetchone()[0],
            "last_successful_run": db.execute(
                "SELECT MAX(timestamp) FROM processing_log WHERE status='success'"
            ).fetchone()[0],
        }


@router.post("/csv/export", dependencies=[Depends(require_api_key)])
def csv_export():
    export_csv_data()
    return {"status": "exported"}


@router.post("/csv/import", dependencies=[Depends(require_api_key)])
def csv_import():
    import_csv_data()
    return {"status": "imported"}
