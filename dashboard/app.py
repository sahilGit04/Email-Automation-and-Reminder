import streamlit as st
import pandas as pd
import plotly.express as px
import os
from datetime import datetime

# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------

st.set_page_config(
    page_title="MailFlowX - Email Automation Platform",
    layout="wide"
)
# ---------------------------------------------------
# CUSTOM CSS
# ---------------------------------------------------

st.markdown("""
<style>

.main {
    background-color: #0E1117;
}

.metric-card {
    background-color: #1c1f26;
    padding: 22px;
    border-radius: 16px;
    text-align: center;
    box-shadow: 0px 4px 18px rgba(0,0,0,0.35);
    border: 1px solid #2a2f3a;
}

.metric-title {
    font-size: 18px;
    color: #9ca3af;
    margin-bottom: 10px;
}

.metric-value {
    font-size: 36px;
    font-weight: bold;
    color: white;
}

.section-header {
    font-size: 28px;
    font-weight: bold;
    margin-top: 10px;
    margin-bottom: 15px;
}

.small-card {
    background-color: #1c1f26;
    padding: 15px;
    border-radius: 14px;
    border: 1px solid #2a2f3a;
}

</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------
# SIDEBAR
# ---------------------------------------------------

st.sidebar.title("📧 MailFlowX -Automation Platform")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Campaign Analytics",
        "Queue Monitor",
        "Reports",
        "System Logs"
    ]
)

# ---------------------------------------------------
# FILES
# ---------------------------------------------------

analytics_file = "analytics/analytics.csv"
queue_file = "queue/pending_queue.csv"

# ---------------------------------------------------
# LOAD DATA
# ---------------------------------------------------

if os.path.exists(analytics_file):
    analytics_df = pd.read_csv(analytics_file)
else:
    analytics_df = pd.DataFrame(
        columns=["campaign", "department", "status"]
    )

if os.path.exists(queue_file):
    queue_df = pd.read_csv(queue_file)
else:
    queue_df = pd.DataFrame()

# ---------------------------------------------------
# METRICS
# ---------------------------------------------------

successful = len(
    analytics_df[
        analytics_df["status"] == "SUCCESS"
    ]
)

failed = len(
    analytics_df[
        analytics_df["status"] == "FAILED"
    ]
)

pending = len(
    analytics_df[
        analytics_df["status"] == "PENDING"
    ]
)

total_emails = successful + failed + pending

success_rate = (
    round((successful / total_emails) * 100, 2)
    if total_emails > 0 else 0
)

active_campaigns = analytics_df["campaign"].nunique()

# ---------------------------------------------------
# DASHBOARD PAGE
# ---------------------------------------------------

if page == "Dashboard":

    st.title("📨 MailFlowX - Email Automation Dashboard")

    st.markdown(
        "Monitor campaigns, analytics, reports, queues, and automation workflows."
    )

    st.markdown("")

    # ---------------------------------------------------
    # KPI CARDS
    # ---------------------------------------------------

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Total Emails</div>
            <div class="metric-value">{total_emails}</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Successful</div>
            <div class="metric-value">{successful}</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Failed</div>
            <div class="metric-value">{failed}</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Success Rate</div>
            <div class="metric-value">{success_rate}%</div>
        </div>
        """, unsafe_allow_html=True)

    with col5:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Campaigns</div>
            <div class="metric-value">{active_campaigns}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # ---------------------------------------------------
    # CHARTS
    # ---------------------------------------------------

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:

        st.subheader("Department Usage")

        dept_data = (
            analytics_df["department"]
            .value_counts()
            .reset_index()
        )

        dept_data.columns = ["Department", "Emails"]

        fig1 = px.bar(
            dept_data,
            x="Department",
            y="Emails",
            text="Emails",
            color="Emails",
            height=450
        )

        fig1.update_layout(
            xaxis_title="Department",
            yaxis_title="Emails",
            xaxis_tickangle=-15
        )

        st.plotly_chart(fig1, use_container_width=True)

    with chart_col2:

        st.subheader("Success vs Failure")

        pie_df = pd.DataFrame({
            "Status": ["Successful", "Failed"],
            "Count": [successful, failed]
        })

        fig2 = px.pie(
            pie_df,
            names="Status",
            values="Count",
            hole=0.55
        )

        st.plotly_chart(fig2, use_container_width=True)

    # ---------------------------------------------------
    # DAILY EMAIL TREND
    # ---------------------------------------------------

    st.subheader("Daily Email Volume")

    trend_df = pd.DataFrame({
        "Day": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "Emails": [55, 70, 62, 88, 120, 75, 48]
    })

    fig3 = px.line(
        trend_df,
        x="Day",
        y="Emails",
        markers=True
    )

    fig3.update_layout(
        xaxis_title="Day",
        yaxis_title="Emails Sent"
    )

    st.plotly_chart(fig3, use_container_width=True)

    # ---------------------------------------------------
    # RECENT CAMPAIGNS
    # ---------------------------------------------------

    st.subheader("Recent Campaign Activity")

    recent_df = pd.DataFrame({
        "Campaign": [
            "HR Interview Reminder",
            "Sales Followup",
            "Invoice Reminder",
            "Training Webinar",
            "Payroll Notification"
        ],
        "Department": [
            "HR",
            "Sales",
            "Finance",
            "Training",
            "Finance"
        ],
        "Status": [
            "Completed",
            "Running",
            "Completed",
            "Failed",
            "Completed"
        ],
        "Timestamp": [
            datetime.now(),
            datetime.now(),
            datetime.now(),
            datetime.now(),
            datetime.now()
        ]
    })

    st.dataframe(recent_df, use_container_width=True)

# ---------------------------------------------------
# CAMPAIGN ANALYTICS
# ---------------------------------------------------

elif page == "Campaign Analytics":

    st.title("📊 Campaign Analytics")

    st.markdown(
        "Analyze campaign performance and departmental activity."
    )

    campaign_data = (
        analytics_df["campaign"]
        .value_counts()
        .reset_index()
    )

    campaign_data.columns = ["Campaign", "Emails"]

    fig4 = px.bar(
        campaign_data,
        x="Campaign",
        y="Emails",
        text="Emails",
        color="Emails",
        height=550
    )

    fig4.update_layout(
        xaxis_title="Campaign",
        yaxis_title="Email Count",
        xaxis_tickangle=-20
    )

    st.plotly_chart(fig4, use_container_width=True)

    st.subheader("Campaign Dataset")

    st.dataframe(
        analytics_df,
        use_container_width=True
    )

# ---------------------------------------------------
# QUEUE MONITOR
# ---------------------------------------------------

elif page == "Queue Monitor":

    st.title("📬 Queue Monitor")

    st.markdown(
        "Track pending and processed automation queues."
    )

    if queue_df.empty:

        st.warning("Queue data not available.")

    else:

        st.dataframe(
            queue_df,
            use_container_width=True
        )

# ---------------------------------------------------
# REPORTS PAGE
# ---------------------------------------------------

elif page == "Reports":

    st.title("📁 Generated Reports")

    st.markdown(
        "Download automation reports and campaign summaries."
    )

    stat1, stat2, stat3, stat4 = st.columns(4)

    with stat1:
        st.markdown(f"""
        <div class="small-card">
            <h4>Total Campaigns</h4>
            <h2>{active_campaigns}</h2>
        </div>
        """, unsafe_allow_html=True)

    with stat2:
        st.markdown(f"""
        <div class="small-card">
            <h4>Departments</h4>
            <h2>{analytics_df["department"].nunique()}</h2>
        </div>
        """, unsafe_allow_html=True)

    with stat3:
        st.markdown(f"""
        <div class="small-card">
            <h4>Success Rate</h4>
            <h2>{success_rate}%</h2>
        </div>
        """, unsafe_allow_html=True)

    with stat4:
        st.markdown(f"""
        <div class="small-card">
            <h4>Failed Emails</h4>
            <h2>{failed}</h2>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    if os.path.exists("outputs"):

        files = os.listdir("outputs")

        if len(files) == 0:

            st.warning("No reports generated yet.")

        else:

            for file in files:

                col1, col2 = st.columns([5, 1])

                with col1:

                    st.markdown(f"""
                    ### 📄 {file}

                    Automated report generated from campaign executions and analytics tracking.
                    """)

                with col2:

                    file_path = f"outputs/{file}"

                    with open(file_path, "rb") as f:

                        st.download_button(
                            label="Download",
                            data=f,
                            file_name=file,
                            mime="text/csv",
                            use_container_width=True
                        )

                st.markdown("---")

# ---------------------------------------------------
# LOGS PAGE
# ---------------------------------------------------

elif page == "System Logs":

    st.title("🖥️ System Logs")

    st.markdown(
        "Monitor application activity and execution logs."
    )

    if os.path.exists("logs/app.log"):

        with open("logs/app.log", "r") as file:

            logs = file.read()

            st.text_area(
                "Application Logs",
                logs,
                height=550
            )

    else:

        st.warning("Log file not found.")