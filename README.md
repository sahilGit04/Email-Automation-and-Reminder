# MailFlowX

MailFlowX is a local email automation project built with Python. It combines a FastAPI service, SQLite storage, Gemini email classification, a Streamlit dashboard, and n8n workflows for email and Slack integrations.

## What it does

- Accepts inbound email data through an API and classifies it by category and priority.
- Detects repeated messages with a unique message ID.
- Extracts meeting details and can summarize an email thread.
- Creates reply drafts for human review. A reviewer can edit, approve, queue, or reject a reply.
- Stores inbound messages, contacts, campaigns, outbound queue items, and processing logs in SQLite.
- Processes due queue items with retry handling. `DRY_RUN=true` keeps messages pending and prevents SMTP sends.
- Shows inbox review, queue status, activity logs, and summary charts in Streamlit.
- Uses n8n for email triggers and Slack or optional Google Calendar actions.

## Design and skills shown

The project separates API routes, database access, AI calls, and email workflow logic into different modules. Pydantic models validate classification output. SQLite constraints help prevent duplicate inbound messages. API routes use an `X-API-Key` check, and generated replies require human approval before entering the outbound queue. Tests cover classification validation and fallback, duplicate handling, reply approval, and SMTP retry behavior.

## Architecture

```text
Email trigger -> n8n -> FastAPI -> Gemini and SQLite
                            |             |
                      Slack / Calendar   Streamlit dashboard
```

The dashboard calls FastAPI, so data and actions use the same API as n8n.

## n8n workflows

The workflow exports are in `workflows/`. They are portable starter workflows; add credentials after importing them into your own n8n instance.

| File | What it does |
| --- | --- |
| `inbound_email_processor.json` | Watches an email inbox, calls the classify endpoint, skips duplicate messages, routes by category and priority, and sends review or meeting notifications. |
| `process_outbound_queue.json` | Runs on a schedule, asks the API to process due queue items, and posts a Slack alert if any fail. |
| `error_handler.json` | Posts a Slack message when a workflow using it fails. Select it in the other workflow’s settings after import. |

The workflow JSON does not include working credentials. Replace the API key and Slack channel placeholders in n8n, then connect your own email, Slack, and optional Calendar credentials. Keep credential values in n8n’s credential store, not in exported JSON. For a project presentation, show the inbound path from email trigger to classification and review, then show the scheduled queue and error notification paths.

## Run locally on Windows

Use Python 3.12 or newer.

1. Create and activate a virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
2. Install the pinned packages:
   ```powershell
   python -m pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env`. Set `API_KEY` and `GEMINI_API_KEY`. Keep `DRY_RUN=true` while testing.
4. Start the API in one terminal:
   ```powershell
   uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
5. Start the dashboard in another activated terminal:
   ```powershell
   streamlit run dashboard/app.py
   ```
6. Optional: start n8n with `npx n8n`, then import the JSON files from `workflows/`. Set up the email and Slack credentials in n8n. Replace `REPLACE_ME_API_KEY` and `REPLACE_ME_SLACK_CHANNEL` in imported nodes with your local values. Configure Google Calendar credentials and its calendar ID only if you use that node. Keep real credentials out of exported workflow JSON.

The database tables are created on API startup. The API does not automatically load old CSV data. The API key is required in the `X-API-Key` header for every route except `/health`.

## Main API routes

| Route | Purpose |
| --- | --- |
| `POST /inbound/classify` | Classify and store an inbound email |
| `POST /inbound/draft-reply` | Generate a reply draft for a stored email |
| `POST /inbound/summarize-thread` | Summarize a list of messages |
| `PATCH /inbound/{id}/reply` | Save an edited reply |
| `POST /inbound/replies/{id}/approve` | Approve and add a reply to the queue |
| `POST /inbound/{id}/reject` | Reject a stored email |
| `GET /inbound`, `GET /queue`, `GET /logs`, `GET /analytics` | View stored project data |
| `POST /queue/process` | Process due outbound queue items |

FastAPI’s interactive API page is available at `http://127.0.0.1:8000/docs` while the API is running.

## Run tests

```powershell
python -m pytest -q
```

Tests use a temporary SQLite database and fake email data. They do not send real email.

## Current limits

Gemini requires a valid API key and can be subject to provider rate limits. Gmail, Slack, and Google Calendar credentials must be configured in n8n or the local environment before those integrations can run. With `DRY_RUN=true`, outbound email stays queued and is not sent.
