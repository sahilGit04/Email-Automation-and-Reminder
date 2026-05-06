import pandas as pd
import os

QUEUE_FILE = "queue/pending_queue.csv"

COLUMNS = [
    "name",
    "email",
    "department",
    "subject",
    "template",
    "event",
    "date",
    "status"
]

def initialize_queue():

    if not os.path.exists("queue"):
        os.makedirs("queue")

    if (
        not os.path.exists(QUEUE_FILE)
        or os.path.getsize(QUEUE_FILE) == 0
    ):

        df = pd.DataFrame(columns=COLUMNS)

        df.to_csv(QUEUE_FILE, index=False)

def add_to_queue(data):

    initialize_queue()

    try:
        df = pd.read_csv(QUEUE_FILE)

    except pd.errors.EmptyDataError:

        df = pd.DataFrame(columns=COLUMNS)

    df = pd.concat(
        [df, pd.DataFrame([data])],
        ignore_index=True
    )

    df.to_csv(QUEUE_FILE, index=False)

def get_pending_queue():

    initialize_queue()

    try:
        df = pd.read_csv(QUEUE_FILE)

    except pd.errors.EmptyDataError:

        df = pd.DataFrame(columns=COLUMNS)

    return df[df["status"] == "PENDING"]

def update_queue_status(index, status):

    df = pd.read_csv(QUEUE_FILE)

    df.at[index, "status"] = status

    df.to_csv(QUEUE_FILE, index=False)