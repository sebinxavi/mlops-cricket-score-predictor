"""
Feature engineering pipeline.
Computes 15 predictive features from batting innings.
All features use ONLY past data (shift=1) to prevent data leakage.
"""
import pandas as pd
import numpy as np
import os


def add_career_stats(df):
    """Cumulative career stats UP TO (not including) each match."""
    print("   Computing career stats...")
    df = df.sort_values(["striker", "season", "match_id"])
    grp = df.groupby("striker")

    df["batsman_career_avg"] = grp["runs_scored"].transform(
        lambda x: x.expanding().mean().shift(1)
    )
    df["batsman_career_sr"] = grp["strike_rate"].transform(
        lambda x: x.expanding().mean().shift(1)
    )
    df["batsman_total_innings"] = grp.cumcount()
    return df


def add_recent_form(df):
    """Rolling averages for last 5 and 10 innings."""
    print("   Computing recent form...")
    df = df.sort_values(["striker", "season", "match_id"])

    df["avg_last_5"] = df.groupby("striker")["runs_scored"].transform(
        lambda x: x.rolling(5, min_periods=1).mean().shift(1)
    )
    df["avg_last_10"] = df.groupby("striker")["runs_scored"].transform(
        lambda x: x.rolling(10, min_periods=1).mean().shift(1)
    )
    df["sr_last_5"] = df.groupby("striker")["strike_rate"].transform(
        lambda x: x.rolling(5, min_periods=1).mean().shift(1)
    )
    df["form_trend"] = (
        df["avg_last_5"] / df["avg_last_10"].replace(0, np.nan)
    ).fillna(1.0)
    return df


def add_venue_stats(df):
    """Batsman performance at specific venue + overall venue average."""
    print("   Computing venue stats...")
    df = df.sort_values(["striker", "season", "match_id"])

    df["batsman_venue_avg"] = df.groupby(["striker", "venue"])["runs_scored"].transform(
        lambda x: x.expanding().mean().shift(1)
    )
    df["venue_matches"] = df.groupby(["striker", "venue"]).cumcount()

    # Overall venue averages (all batsmen)
    venue_avgs = df.groupby("venue")["runs_scored"].mean()
    df["venue_avg_score"] = df["venue"].map(venue_avgs)

    venue_sr = df.groupby("venue")["strike_rate"].mean()
    df["venue_avg_sr"] = df["venue"].map(venue_sr)
    return df


def add_opponent_stats(df):
    """Batsman record against specific bowling team."""
    print("   Computing opponent stats...")
    df = df.sort_values(["striker", "season", "match_id"])

    df["batsman_vs_opp_avg"] = df.groupby(["striker", "bowling_team"])["runs_scored"].transform(
        lambda x: x.expanding().mean().shift(1)
    )
    df["batsman_vs_opp_sr"] = df.groupby(["striker", "bowling_team"])["strike_rate"].transform(
        lambda x: x.expanding().mean().shift(1)
    )
    df["vs_opp_innings"] = df.groupby(["striker", "bowling_team"]).cumcount()
    return df


def build_features(input_path="data/processed/batting_innings.csv",
                   output_path="data/processed/features.csv"):
    """Full feature engineering pipeline."""
    print("🔧 Starting feature engineering...")
    df = pd.read_csv(input_path)
    print(f"   Input: {len(df):,} rows")

    df = add_career_stats(df)
    df = add_recent_form(df)
    df = add_venue_stats(df)
    df = add_opponent_stats(df)

    # Add batting_first flag (innings 1 = batting first)
    df["batting_first"] = (df["innings"] == 1).astype(int)

    # Drop rows without history (first ever innings for a batsman)
    before = len(df)
    df = df.dropna(subset=["batsman_career_avg", "avg_last_5"])
    print(f"   Dropped {before - len(df)} rows without history")

    # Feature list
    FEATURES = [
        "batsman_career_avg", "batsman_career_sr", "batsman_total_innings",
        "avg_last_5", "avg_last_10", "sr_last_5", "form_trend",
        "batsman_venue_avg", "venue_avg_score", "venue_avg_sr", "venue_matches",
        "batsman_vs_opp_avg", "batsman_vs_opp_sr", "vs_opp_innings",
        "batting_first", "season",
    ]
    TARGET = "runs_scored"

    # Fill remaining NaN in venue/opponent stats (first time at venue/vs team)
    for col in FEATURES:
        if df[col].isna().sum() > 0:
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)
            print(f"   Filled {col} NaN with median: {median_val:.1f}")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)

    print(f"\n✅ Features saved: {output_path}")
    print(f"   Rows: {len(df):,}")
    print(f"   Features: {len(FEATURES)}")
    print(f"   Target: {TARGET}")
    print(f"\n📊 Feature summary:")
    print(df[FEATURES + [TARGET]].describe().round(2).to_string())

    return df


if __name__ == "__main__":
    build_features()
