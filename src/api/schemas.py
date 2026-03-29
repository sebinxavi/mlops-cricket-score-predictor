from pydantic import BaseModel, Field
from typing import Optional


class PredictionRequest(BaseModel):
    batsman_name: str = Field(..., example="Virat Kohli")
    opponent: str = Field(..., example="Mumbai Indians")
    venue: str = Field(..., example="M Chinnaswamy Stadium")
    season: int = Field(default=2025, example=2025)
    batsman_career_avg: float = Field(..., example=36.2)
    batsman_career_sr: float = Field(..., example=131.5)
    batsman_total_innings: int = Field(..., example=230)
    avg_last_5: float = Field(..., example=45.8)
    avg_last_10: float = Field(..., example=38.3)
    sr_last_5: float = Field(..., example=142.0)
    form_trend: float = Field(default=1.0, example=1.19)
    batsman_venue_avg: float = Field(default=25.0, example=42.5)
    venue_avg_score: float = Field(default=28.0, example=28.3)
    venue_avg_sr: float = Field(default=130.0, example=135.0)
    venue_matches: int = Field(default=0, example=12)
    batsman_vs_opp_avg: float = Field(default=25.0, example=34.7)
    batsman_vs_opp_sr: float = Field(default=125.0, example=128.0)
    vs_opp_innings: int = Field(default=0, example=18)
    batting_first: int = Field(default=1, example=1)


class PredictionResponse(BaseModel):
    batsman: str
    predicted_runs: float
    confidence_low: float
    confidence_high: float
    top_factors: list
    model_version: str


class PlayerSummary(BaseModel):
    name: str
    team: str
    career_avg: float
    career_sr: float
    total_innings: int
    last_5_avg: float
    last_5_sr: float


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    total_players: int
    data_seasons: str
