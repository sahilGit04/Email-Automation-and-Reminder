import pandas as pd
import os

ANALYTICS_FILE = "analytics/analytics.csv"

COLUMNS = [
    "campaign",
    "department",
    "status"
]

def initialize_analytics():

    if not os.path.exists("analytics"):
        os.makedirs("analytics")

    if (
        not os.path.exists(ANALYTICS_FILE)
        or os.path.getsize(ANALYTICS_FILE) == 0
    ):

        df = pd.DataFrame(columns=COLUMNS)

        df.to_csv(ANALYTICS_FILE, index=False)

def update_analytics(campaign, department, status):

    initialize_analytics()

    try:
        df = pd.read_csv(ANALYTICS_FILE)

    except pd.errors.EmptyDataError:

        df = pd.DataFrame(columns=COLUMNS)

    new_data = {
        "campaign": campaign,
        "department": department,
        "status": status
    }

    df = pd.concat(
        [df, pd.DataFrame([new_data])],
        ignore_index=True
    )

    df.to_csv(ANALYTICS_FILE, index=False)

def get_analytics():

    initialize_analytics()

    try:
        df = pd.read_csv(ANALYTICS_FILE)

    except pd.errors.EmptyDataError:

        df = pd.DataFrame(columns=COLUMNS)

    return df