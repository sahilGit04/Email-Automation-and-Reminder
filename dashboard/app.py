import os

import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
st.set_page_config(page_title="MailFlowX", layout="wide")
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
HEADERS = {"X-API-Key": os.getenv("API_KEY", "")}


def api(path, method="get", **kwargs):
    try:
        response = requests.request(
            method, f"{API_URL}{path}", headers=HEADERS, timeout=10, **kwargs
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        st.error(f"API unavailable: {error}")
        return None


st.title("MailFlowX")
page = st.sidebar.radio("Page", ["Overview", "Inbox Review", "Queue", "Logs"])

if page == "Overview":
    data = api("/analytics")
    if data:
        queue = data["queue"]
        a, b, c, d = st.columns(4)
        a.metric("Inbound processed", data["inbound_count"])
        b.metric("Sent", queue.get("sent") or 0)
        c.metric("Failed", queue.get("failed") or 0)
        d.metric("Pending", queue.get("pending") or 0)
        st.caption(
            f"Last successful run: {data['last_successful_run'] or 'No successful run yet'}"
        )
        left, right = st.columns(2)
        left.subheader("Email categories")
        if data["categories"]:
            left.plotly_chart(
                px.pie(
                    pd.DataFrame(data["categories"]), names="category", values="count"
                ),
                use_container_width=True,
            )
        right.subheader("Daily inbound volume")
        if data["daily"]:
            right.plotly_chart(
                px.bar(pd.DataFrame(data["daily"]), x="day", y="count"),
                use_container_width=True,
            )

elif page == "Inbox Review":
    items = api("/inbound")
    if items:
        for item in items:
            with st.expander(
                f"{item['priority'].upper()} · {item['category']} · {item['subject']} ({item['status']})"
            ):
                st.write(f"From: {item['sender']}")
                st.write(item["summary"])
                if item["status"] == "pending_review":
                    text = st.text_area(
                        "Suggested reply",
                        item["suggested_reply"] or "",
                        key=f"reply-{item['id']}",
                    )
                    left, right = st.columns(2)
                    if left.button("Approve and queue", key=f"approve-{item['id']}"):
                        saved = api(
                            f"/inbound/{item['id']}/reply",
                            "patch",
                            json={"reply": text},
                        )
                        if saved:
                            result = api(
                                f"/inbound/replies/{item['id']}/approve",
                                "post",
                                json={"reply": text},
                            )
                            if result:
                                st.success(f"Queued as #{result['queue_id']}")
                                st.rerun()
                    if right.button("Reject", key=f"reject-{item['id']}"):
                        api(f"/inbound/{item['id']}/reject", "post")
                        st.rerun()

elif page == "Queue":
    items = api("/queue")
    if items:
        st.dataframe(pd.DataFrame(items), use_container_width=True)
    if st.button("Process due queue (respects DRY_RUN)"):
        result = api("/queue/process", "post")
        if result:
            st.success(
                f"Processed {result['processed']} item(s); {len(result['failed'])} failure(s)."
            )

else:
    items = api("/logs")
    if items:
        st.dataframe(pd.DataFrame(items), use_container_width=True)
