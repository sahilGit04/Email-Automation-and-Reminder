import pandas as pd
import os
from datetime import datetime

def save_report(report_data):

    if not os.path.exists("outputs"):
        os.makedirs("outputs")

    df = pd.DataFrame(report_data)

    filename = f"outputs/report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    df.to_csv(filename, index=False)

    print(f"Report saved: {filename}")