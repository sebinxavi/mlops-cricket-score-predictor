import pandas as pd
import numpy as np
import joblib
import os


class MatchPredictor:
    def __init__(self):
        self.model = joblib.load("models/team_model.pkl")
        self.feature_names = joblib.load("models/team_features.pkl")
        self.df = pd.read_csv("data/processed/team_innings.csv")
        self.mae = 27

        self.teams = {}
        for team, grp in self.df.groupby("batting_team"):
            self.teams[team] = grp.sort_values(["season", "match_id"])

        va_path = "data/processed/venue_averages.csv"
        if os.path.exists(va_path):
            va = pd.read_csv(va_path)
            self.venue_avgs = dict(zip(va["venue"], va["avg_total"]))
        else:
            self.venue_avgs = {}

        self.team_list = [
            "Chennai Super Kings", "Mumbai Indians", "Royal Challengers Bengaluru",
            "Kolkata Knight Riders", "Rajasthan Royals", "Delhi Capitals",
            "Punjab Kings", "Sunrisers Hyderabad", "Gujarat Titans", "Lucknow Super Giants",
        ]
        self.venues = {
            "Wankhede": "Wankhede Stadium, Mumbai",
            "Chinnaswamy": "M Chinnaswamy Stadium, Bengaluru",
            "Chepauk": "MA Chidambaram Stadium, Chepauk, Chennai",
            "Eden Gardens": "Eden Gardens, Kolkata",
            "Mohali": "Punjab Cricket Association IS Bindra Stadium, Mohali, Chandigarh",
            "Rajiv Gandhi": "Rajiv Gandhi International Stadium, Uppal, Hyderabad",
            "Arun Jaitley": "Arun Jaitley Stadium, Delhi",
            "Narendra Modi": "Narendra Modi Stadium, Ahmedabad",
            "Sawai Mansingh": "Sawai Mansingh Stadium, Jaipur",
            "Dharamsala": "Himachal Pradesh Cricket Association Stadium, Dharamsala",
            "Lucknow": "Bharat Ratna Shri Atal Bihari Vajpayee Ekana Cricket Stadium, Lucknow",
            "Guwahati": "Barsapara Cricket Stadium, Guwahati",
        }

    def find_venue(self, key):
        full = self.venues.get(key, key)
        if full in self.venue_avgs:
            return full
        for v in self.venue_avgs:
            if key.lower() in v.lower():
                return v
        for v in self.df["venue"].unique():
            if key.lower() in v.lower():
                return v
        return full

    def get_venue_avg(self, venue):
        if venue in self.venue_avgs:
            return self.venue_avgs[venue]
        for v, a in self.venue_avgs.items():
            if venue.lower() in v.lower() or v.lower() in venue.lower():
                return a
        vd = self.df[self.df["venue"] == venue]
        return round(vd["total_runs"].mean(), 1) if len(vd) > 0 else 155.0

    def get_team_features(self, bat_team, bowl_team, venue, bat_first=1):
        if bat_team not in self.teams:
            return None
        grp = self.teams[bat_team]
        l5 = grp.tail(5)
        l10 = grp.tail(10)

        og = grp[grp["bowling_team"] == bowl_team]
        vs_avg = og["total_runs"].mean() if len(og) > 0 else grp["total_runs"].mean()

        vg = grp[grp["venue"] == venue]
        tv_avg = vg["total_runs"].mean() if len(vg) > 0 else grp["total_runs"].mean()

        va = self.get_venue_avg(venue)

        va_all = self.df[self.df["venue"] == venue]
        v_rr = va_all["run_rate"].mean() if len(va_all) > 0 else self.df["run_rate"].mean()

        fi = self.df[(self.df["venue"] == venue) & (self.df["innings"] == 1) & (self.df["season"] >= 2024)]
        if len(fi) == 0:
            fi = self.df[(self.df["venue"] == venue) & (self.df["innings"] == 1)]
        v_fi = fi["total_runs"].mean() if len(fi) > 0 else 160.0

        ob = self.df[self.df["bowling_team"] == bowl_team]
        ob_avg = ob["total_runs"].mean() if len(ob) > 0 else 155.0
        ob_l5 = ob.sort_values(["season", "match_id"]).tail(5)["total_runs"].mean()

        return {
            "team_avg_last5": round(l5["total_runs"].mean(), 2),
            "team_avg_last10": round(l10["total_runs"].mean(), 2),
            "team_career_avg": round(grp["total_runs"].mean(), 2),
            "team_rr_last5": round(l5["run_rate"].mean(), 2) if "run_rate" in l5 else 8.0,
            "team_form": round(l5["total_runs"].mean() / max(l10["total_runs"].mean(), 1), 2),
            "vs_opponent_avg": round(vs_avg, 2),
            "vs_opponent_matches": len(og),
            "team_venue_avg": round(tv_avg, 2),
            "venue_avg_total": round(va, 2),
            "venue_avg_rr": round(v_rr, 2),
            "team_venue_matches": len(vg),
            "opp_bowling_avg": round(ob_avg, 2),
            "opp_bowling_last5": round(ob_l5, 2),
            "team_total_matches": len(grp),
            "batting_first": bat_first,
            "venue_first_inn_avg": round(v_fi, 2),
            "season": 2026,
        }

    def predict_team(self, bat_team, bowl_team, venue, bat_first=1):
        f = self.get_team_features(bat_team, bowl_team, venue, bat_first)
        if f is None:
            return None
        X = pd.DataFrame([f])[self.feature_names]
        pred = max(100, round(float(self.model.predict(X)[0])))
        fv = f["team_form"]
        fl = "\U0001f525 Hot" if fv > 1.15 else "\u2744\ufe0f Cold" if fv < 0.85 else "\u27a1\ufe0f Steady"
        ins = []
        va = f["venue_avg_total"]
        ins.append("High-scoring venue (avg {:.0f})".format(va) if va > 170 else
                   "Low-scoring venue (avg {:.0f})".format(va) if va < 145 else
                   "Balanced venue (avg {:.0f})".format(va))
        if f["vs_opponent_matches"] > 5:
            ins.append("Avg {:.0f} vs opponent ({} matches)".format(f["vs_opponent_avg"], f["vs_opponent_matches"]))
        if fv > 1.15:
            ins.append("Hot form (last 5: {:.0f})".format(f["team_avg_last5"]))
        elif fv < 0.85:
            ins.append("Poor form (last 5: {:.0f})".format(f["team_avg_last5"]))
        if f["opp_bowling_last5"] > 170:
            ins.append("Opp bowling leaking runs ({:.0f})".format(f["opp_bowling_last5"]))
        elif f["opp_bowling_last5"] < 140:
            ins.append("Strong opp bowling ({:.0f})".format(f["opp_bowling_last5"]))
        return {
            "team": bat_team, "predicted_total": pred,
            "range_low": max(100, pred - self.mae), "range_high": pred + self.mae,
            "batting": "First" if bat_first == 1 else "Chasing",
            "form": fl, "form_value": round(fv, 2),
            "last_5_avg": round(f["team_avg_last5"]), "last_10_avg": round(f["team_avg_last10"]),
            "career_avg": round(f["team_career_avg"]),
            "vs_opponent": round(f["vs_opponent_avg"]), "vs_opponent_matches": f["vs_opponent_matches"],
            "at_venue": round(f["team_venue_avg"]), "venue_avg": round(f["venue_avg_total"]),
            "opp_bowling": round(f["opp_bowling_last5"]), "insights": ins,
        }

    def predict_match(self, team1, team2, venue, venue_full=None):
        if venue_full is None:
            venue_full = self.find_venue(venue)
        t1 = self.predict_team(team1, team2, venue_full, 1)
        t2 = self.predict_team(team2, team1, venue_full, 0)
        if t1 and t2:
            d = t1["predicted_total"] - t2["predicted_total"]
            if abs(d) < 8: w, wp, c = None, 50, "Too close to call"
            elif abs(d) < 20: w, wp, c = team1 if d > 0 else team2, min(65, 50+abs(d)), "Competitive"
            else: w, wp, c = team1 if d > 0 else team2, min(75, 50+abs(d)), "Clear favourite"
        else:
            w, wp, c = None, 50, "Unknown"
        return {"match": "{} vs {}".format(team1, team2), "venue": venue_full,
                "team1": t1, "team2": t2, "predicted_winner": w, "win_confidence": wp, "closeness": c}

    def get_teams(self):
        return self.team_list

    def get_venues(self):
        return self.venues
