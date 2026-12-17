import os

import pandas as pd

from src.database import get_engine


def export():
    os.makedirs("powerbi", exist_ok=True)
    df = pd.read_sql("SELECT * FROM climate_combined", get_engine())
    df.to_csv("powerbi/climate_combined.csv", index=False)
    print(f"Exported {len(df)} rows to powerbi/climate_combined.csv")


if __name__ == "__main__":
    export()