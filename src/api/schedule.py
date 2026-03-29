"""
IPL 2026 Schedule — hardcoded first 20 matches + auto-detection of next match.
"""
from datetime import datetime, date

# IPL 2026 Schedule (Match No, Date, Team1, Team2, Venue)
IPL_2026_SCHEDULE = [
    (1,  "2026-03-28", "Royal Challengers Bengaluru", "Sunrisers Hyderabad", "Chinnaswamy"),
    (2,  "2026-03-29", "Mumbai Indians", "Kolkata Knight Riders", "Wankhede"),
    (3,  "2026-03-30", "Rajasthan Royals", "Chennai Super Kings", "Sawai Mansingh"),
    (4,  "2026-03-31", "Punjab Kings", "Gujarat Titans", "Mohali"),
    (5,  "2026-04-01", "Lucknow Super Giants", "Delhi Capitals", "Lucknow"),
    (6,  "2026-04-02", "Kolkata Knight Riders", "Sunrisers Hyderabad", "Eden Gardens"),
    (7,  "2026-04-03", "Chennai Super Kings", "Punjab Kings", "Chepauk"),
    (8,  "2026-04-04", "Delhi Capitals", "Mumbai Indians", "Arun Jaitley"),
    (9,  "2026-04-04", "Gujarat Titans", "Rajasthan Royals", "Narendra Modi"),
    (10, "2026-04-05", "Sunrisers Hyderabad", "Lucknow Super Giants", "Rajiv Gandhi"),
    (11, "2026-04-05", "Royal Challengers Bengaluru", "Chennai Super Kings", "Chinnaswamy"),
    (12, "2026-04-06", "Kolkata Knight Riders", "Punjab Kings", "Eden Gardens"),
    (13, "2026-04-07", "Rajasthan Royals", "Mumbai Indians", "Sawai Mansingh"),
    (14, "2026-04-08", "Delhi Capitals", "Gujarat Titans", "Arun Jaitley"),
    (15, "2026-04-09", "Lucknow Super Giants", "Royal Challengers Bengaluru", "Lucknow"),
    (16, "2026-04-10", "Chennai Super Kings", "Kolkata Knight Riders", "Chepauk"),
    (17, "2026-04-10", "Mumbai Indians", "Sunrisers Hyderabad", "Wankhede"),
    (18, "2026-04-11", "Punjab Kings", "Rajasthan Royals", "Mohali"),
    (19, "2026-04-12", "Gujarat Titans", "Lucknow Super Giants", "Narendra Modi"),
    (20, "2026-04-13", "Delhi Capitals", "Chennai Super Kings", "Arun Jaitley"),
    (21, "2026-04-13", "Sunrisers Hyderabad", "Punjab Kings", "Rajiv Gandhi"),
    (22, "2026-04-14", "Mumbai Indians", "Rajasthan Royals", "Wankhede"),
    (23, "2026-04-15", "Royal Challengers Bengaluru", "Kolkata Knight Riders", "Chinnaswamy"),
    (24, "2026-04-16", "Lucknow Super Giants", "Gujarat Titans", "Lucknow"),
    (25, "2026-04-17", "Chennai Super Kings", "Mumbai Indians", "Chepauk"),
    (26, "2026-04-17", "Delhi Capitals", "Sunrisers Hyderabad", "Arun Jaitley"),
    (27, "2026-04-18", "Punjab Kings", "Royal Challengers Bengaluru", "Mohali"),
    (28, "2026-04-19", "Kolkata Knight Riders", "Rajasthan Royals", "Eden Gardens"),
    (29, "2026-04-20", "Gujarat Titans", "Chennai Super Kings", "Narendra Modi"),
    (30, "2026-04-20", "Lucknow Super Giants", "Mumbai Indians", "Lucknow"),
]


def get_todays_matches():
    today = date.today().isoformat()
    return [m for m in IPL_2026_SCHEDULE if m[1] == today]


def get_upcoming_matches(n=5):
    today = date.today().isoformat()
    upcoming = [m for m in IPL_2026_SCHEDULE if m[1] >= today]
    return upcoming[:n]


def get_past_matches():
    today = date.today().isoformat()
    return [m for m in IPL_2026_SCHEDULE if m[1] < today]


def get_next_match():
    today = date.today().isoformat()
    for m in IPL_2026_SCHEDULE:
        if m[1] >= today:
            return m
    return None


def format_match(m):
    match_no, dt, team1, team2, venue = m
    match_date = datetime.strptime(dt, "%Y-%m-%d")
    return {
        "match_no": match_no,
        "date": dt,
        "day": match_date.strftime("%A"),
        "date_display": match_date.strftime("%d %b %Y"),
        "team1": team1,
        "team2": team2,
        "venue": venue,
    }
