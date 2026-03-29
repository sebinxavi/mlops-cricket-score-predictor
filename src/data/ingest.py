import pandas as pd
import os
import zipfile
import requests


def download_cricsheet(output_dir="data/raw"):
    url = "https://cricsheet.org/downloads/ipl_csv2.zip"
    zip_path = os.path.join(output_dir, "ipl_csv2.zip")
    os.makedirs(output_dir, exist_ok=True)

    if os.path.exists(zip_path):
        print("📦 Data already downloaded, skipping...")
    else:
        print("📥 Downloading IPL data from Cricsheet...")
        resp = requests.get(url, stream=True, timeout=120)
        resp.raise_for_status()
        with open(zip_path, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"   Downloaded: {os.path.getsize(zip_path) / 1024 / 1024:.1f} MB")

        with zipfile.ZipFile(zip_path, "r") as z:
            z.extractall(output_dir)

    csv_count = len([f for f in os.listdir(output_dir) if f.endswith(".csv")])
    print(f"✅ {csv_count} CSV files ready")
    return output_dir


def parse_to_innings(raw_dir="data/raw"):
    csv_files = sorted([f for f in os.listdir(raw_dir) if f.endswith(".csv") and not f.startswith("_")])
    print(f"📊 Parsing {len(csv_files)} match files...")

    all_dfs = []
    for i, f in enumerate(csv_files):
        try:
            df = pd.read_csv(os.path.join(raw_dir, f), low_memory=False)
            if "match_id" not in df.columns:
                continue
            all_dfs.append(df)
        except Exception:
            continue
        if (i + 1) % 500 == 0:
            print(f"   Processed {i + 1}/{len(csv_files)}...")

    bbb = pd.concat(all_dfs, ignore_index=True)
    print(f"   Total deliveries: {len(bbb):,}")

    innings = bbb.groupby(
        ["match_id", "season", "venue", "batting_team", "bowling_team", "striker", "innings"]
    ).agg(
        runs_scored=("runs_off_bat", "sum"),
        balls_faced=("runs_off_bat", "count"),
        fours=("runs_off_bat", lambda x: (x == 4).sum()),
        sixes=("runs_off_bat", lambda x: (x == 6).sum()),
    ).reset_index()

    innings["strike_rate"] = (innings["runs_scored"] / innings["balls_faced"].replace(0, 1) * 100).round(2)
    innings["season"] = innings["season"].astype(str).str[:4].astype(int)
    innings["striker"] = innings["striker"].str.strip()
    innings["batting_team"] = innings["batting_team"].str.strip()
    innings["bowling_team"] = innings["bowling_team"].str.strip()
    innings["venue"] = innings["venue"].str.strip()
    innings = innings.sort_values(["season", "match_id", "innings"]).reset_index(drop=True)

    print(f"✅ Created {len(innings):,} batting innings")
    print(f"   Unique batsmen: {innings['striker'].nunique()}")
    print(f"   Seasons: {innings['season'].min()} to {innings['season'].max()}")
    print(f"   Unique venues: {innings['venue'].nunique()}")
    return innings


if __name__ == "__main__":
    download_cricsheet()
    innings = parse_to_innings()
    os.makedirs("data/processed", exist_ok=True)
    innings.to_csv("data/processed/batting_innings.csv", index=False)
    print(f"💾 Saved: data/processed/batting_innings.csv ({len(innings):,} rows)")
    print(innings[["striker", "batting_team", "venue", "runs_scored", "strike_rate", "season"]].head(10).to_string(index=False))
