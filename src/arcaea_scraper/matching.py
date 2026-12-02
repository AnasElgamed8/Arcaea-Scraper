from arcaea import Arcaea
import pandas as pd
import requests, io
from pathlib import Path


def download_sheet(data_dir: Path):
    print("loading community sheet")
    google_sheet = """https://docs.google.com/spreadsheets/d/e/2PACX-1vTpK2YzTTppr13-tjxtEtVgJY0KhRCfOm33-ZagMIVwhrnn_zkHLabd71h9Cvtb8zx_CP_ZXqiP1PtC/pub?gid=1548130374&single=true&output=csv"""

    try:
        blob = requests.get(google_sheet, timeout=5)
        blob.raise_for_status()
        sheet = io.StringIO(blob.text)
        df = pd.read_csv(sheet)
        df.to_csv(data_dir / "community_sheet.csv", index=False)

    except requests.exceptions.Timeout:
        print("The online sheet timed out. Using the backup sheet")
        df = pd.read_csv(data_dir / "community_sheet.csv")

    except requests.exceptions.RequestException:
        print("Couldn't access the online sheet. Using the backup sheet")
        df = pd.read_csv(data_dir / "community_sheet.csv")

    print("Community sheet loaded")
    return df


scraper = Arcaea()
scraper.save_scores()
clean_scores: pd.DataFrame = scraper._all_scores_cleaned
community_sheet = download_sheet(scraper.data_dir)

community_sheet = community_sheet.drop(columns=["Score"])
community_sheet["merge_title"] = community_sheet["Title"].str.strip().str.lower()
clean_scores["merge_title"] = clean_scores["Title"].str.strip().str.lower()

collisions = clean_scores.duplicated(
    subset=["merge_title", "Difficulty"],
    keep=False,
)

for index, row in clean_scores.loc[collisions].iterrows():
    qualified_title = f"{row['Title']} ({row['Artist']})"
    clean_scores.at[index, "merge_title"] = qualified_title.strip().lower()

aliases = {
    "genesis (morrigan feat.lily)": "genesis (morrigan feat. lily)",
}
clean_scores["merge_title"] = clean_scores["merge_title"].replace(aliases)

personalized_community_sheet = pd.merge(
    left=community_sheet,
    right=clean_scores[["merge_title", "Difficulty", "Score"]],
    on=["merge_title", "Difficulty"],
    how="left",
    validate="1:1",
)
personalized_community_sheet = personalized_community_sheet.drop(
    columns=["merge_title"]
)
personalized_community_sheet.to_csv(
    scraper.data_dir / "personalized_community_sheet.csv", index=False
)
