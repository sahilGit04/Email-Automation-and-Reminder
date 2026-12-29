from typing import Literal

from pydantic import BaseModel, Field, field_validator


class MeetingFields(BaseModel):
    proposed_date: str | None = None
    proposed_time: str | None = None
    duration: str | None = None
    location: str | None = None


class Classification(BaseModel):
    category: Literal[
        "meeting_request",
        "action_required",
        "question",
        "invoice_payment",
        "newsletter_fyi",
        "spam",
        "other",
        "needs_review",
    ]
    priority: Literal["high", "medium", "low"] = "medium"
    summary: str = Field(min_length=1, max_length=300)
    meeting: MeetingFields = Field(default_factory=MeetingFields)

    @field_validator("summary")
    @classmethod
    def keep_summary_on_one_line(cls, value):
        return " ".join(value.split())


class ReplyDraft(BaseModel):
    suggested_reply: str = Field(min_length=1, max_length=5000)


class ThreadSummary(BaseModel):
    summary: str = Field(min_length=1, max_length=1000)
    open_action_items: list[str] = Field(default_factory=list)
