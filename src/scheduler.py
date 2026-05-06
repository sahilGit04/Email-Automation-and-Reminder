import pandas as pd
import schedule
import time
from datetime import datetime

from src.template_manager import load_template
from src.email_sender import send_email
from src.report_generator import save_report
from src.utils import setup_logger
from src.queue_manager import (
    initialize_queue,
    add_to_queue,
    get_pending_queue,
    update_queue_status
)
from src.analytics import (
    initialize_analytics,
    update_analytics
)

logger = setup_logger()

report_data = []

def load_campaigns():

    return pd.read_csv("campaigns/campaigns.csv")

def create_queue():

    contacts = pd.read_csv("data/contacts.csv")

    campaigns = load_campaigns()

    for _, campaign in campaigns.iterrows():

        for _, contact in contacts.iterrows():

            if contact["department"] == campaign["department"]:

                queue_data = {
                    "name": contact["name"],
                    "email": contact["email"],
                    "department": contact["department"],
                    "subject": campaign["subject"],
                    "template": campaign["template"],
                    "event": campaign["event"],
                    "date": campaign["date"],
                    "status": "PENDING"
                }

                add_to_queue(queue_data)

def process_queue():

    pending_queue = get_pending_queue()

    for index, row in pending_queue.iterrows():

        template = load_template(row["template"])

        message = template.format(
            name=row["name"],
            event=row["event"],
            date=row["date"],
            department=row["department"]
        )

        status = send_email(
            receiver=row["email"],
            subject=row["subject"],
            body=message,
            dry_run=True
        )

        update_queue_status(index, status)

        update_analytics(
            campaign=row["subject"],
            department=row["department"],
            status=status
        )

        logger.info(f"{row['email']} - {status}")

        report_data.append({
            "name": row["name"],
            "email": row["email"],
            "department": row["department"],
            "event": row["event"],
            "status": status,
            "timestamp": datetime.now()
        })

    save_report(report_data)

def start_scheduler():

    initialize_queue()
    initialize_analytics()

    create_queue()

    schedule.every(1).minutes.do(process_queue)

    print("Automation Scheduler Started...")

    while True:

        schedule.run_pending()

        time.sleep(1)