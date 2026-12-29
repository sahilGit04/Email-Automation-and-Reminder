import json
import os
from pathlib import Path

from app.ai.schemas import Classification, ReplyDraft, ThreadSummary

PROMPT_FILE = Path(__file__).parents[1] / "prompts" / "email_prompts.txt"
MAX_BODY_CHARS = 8000


def _prompt(name, content):
    sections = PROMPT_FILE.read_text(encoding="utf-8").split("\n\n")
    base = next(
        section.split("\n", 1)[1]
        for section in sections
        if section.startswith(f"[{name}]")
    )
    return f"{base}\n\nEmail data:\n{content[:MAX_BODY_CHARS]}"


def _generate(prompt):
    import google.generativeai as genai

    genai.configure(api_key=os.getenv("GEMINI_API_KEY", ""))
    model = genai.GenerativeModel(os.getenv("GEMINI_MODEL", "gemini-2.0-flash"))
    return model.generate_content(prompt).text


def _validated(name, content, schema):
    last_error = None
    for _ in range(2):
        try:
            raw = _generate(_prompt(name, content))
            raw = raw.strip().removeprefix("```json").removesuffix("```").strip()
            return schema.model_validate(json.loads(raw))
        except Exception as error:  # noqa: BLE001 - model calls can fail in several ways
            last_error = error
    raise RuntimeError(
        f"LLM response failed validation or generation: {type(last_error).__name__}"
    )


def classify_email(content):
    return _validated("classify", content, Classification)


def draft_reply(content):
    return _validated("draft_reply", content, ReplyDraft)


def summarize_thread(content):
    return _validated("summarize_thread", content, ThreadSummary)
