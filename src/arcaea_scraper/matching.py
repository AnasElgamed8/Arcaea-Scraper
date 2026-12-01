from arcaea import Arcaea
import pandas as pd
import requests, io
from pathlib import Path


def download_sheet(data_dir: Path):
    google_sheet = """https://docs.google.com/spreadsheets/d/e/2PACX-1vTpK2YzTTppr13-tjxtEtVgJY0KhRCfOm33-ZagMIVwhrnn_zkHLabd71h9Cvtb8zx_CP_ZXqiP1PtC/pub?gid=1548130374&single=true&output=csv"""

    try:
        blob = requests.get(google_sheet, timeout=5)
        blob.raise_for_status()
        sheet = io.StringIO(blob.text)
        df = pd.read_csv(sheet)
    except requests.exceptions.Timeout:
        print("The online sheet timed out. Using the backup sheet")
        df = pd.read_csv(data_dir / "community_sheet.csv")

    except requests.exceptions.RequestException:
        print("Couldn't access the online sheet. Using the backup sheet")
        df = pd.read_csv(data_dir / "community_sheet.csv")
    return df

    on=["merge_title", "Difficulty"],
    how="left",
)

final = final.drop(columns=["merge_title"])
final.to_csv(test.data_dir / "sheet2.csv", index=False)
