import smtplib
from email.message import EmailMessage
import os
from dotenv import load_dotenv

load_dotenv()

EMAIL = os.getenv("EMAIL")
PASSWORD = os.getenv("PASSWORD")

MAX_RETRIES = 3

def send_email(receiver, subject, body, dry_run=True):

    if dry_run:
        print(f"[DRY RUN] Email to {receiver}")
        return "DRY_RUN"

    retries = 0

    while retries < MAX_RETRIES:

        try:
            msg = EmailMessage()

            msg["Subject"] = subject
            msg["From"] = EMAIL
            msg["To"] = receiver

            msg.set_content(body)

            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
                smtp.login(EMAIL, PASSWORD)
                smtp.send_message(msg)

            print(f"Email sent to {receiver}")

            return "SUCCESS"

        except Exception as e:

            retries += 1

            print(f"Retry {retries} failed for {receiver}")

            if retries == MAX_RETRIES:
                print(f"Final failure: {e}")
                return "FAILED"