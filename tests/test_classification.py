from app.ai import gemini
from app.ai.schemas import Classification
from app.services import inbound


def test_classification_json_validation():
    result = Classification.model_validate(
        {"category": "question", "priority": "low", "summary": "Asks about time"}
    )
    assert result.category == "question"
    assert result.meeting.proposed_date is None


def test_llm_json_validation_retries_once(monkeypatch):
    attempts = []

    def bad_json(_prompt):
        attempts.append(1)
        return (
            "not-json"
            if len(attempts) == 1
            else '{"category":"other","priority":"low","summary":"FYI"}'
        )

    monkeypatch.setattr(gemini, "_generate", bad_json)
    result = gemini.classify_email("Short test body")
    assert result.category == "other"
    assert len(attempts) == 2


def test_classification_failure_falls_back(monkeypatch):
    monkeypatch.setattr(
        gemini,
        "classify_email",
        lambda _content: (_ for _ in ()).throw(ValueError("offline")),
    )
    result = inbound.classify_email("student@example.org", "Question", "Hello", "m-1")
    assert result["category"] == "needs_review"
