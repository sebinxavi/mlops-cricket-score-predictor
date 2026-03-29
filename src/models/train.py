import pandas as pd
import numpy as np
import mlflow
from xgboost import XGBRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import json
import os


FEATURES = [
    "batsman_career_avg", "batsman_career_sr", "batsman_total_innings",
    "avg_last_5", "avg_last_10", "sr_last_5", "form_trend",
    "batsman_venue_avg", "venue_avg_score", "venue_avg_sr", "venue_matches",
    "batsman_vs_opp_avg", "batsman_vs_opp_sr", "vs_opp_innings",
    "batting_first", "season",
]
TARGET = "runs_scored"


def train(data_path="data/processed/features.csv"):
    print("🏋️ Starting model training...")

    df = pd.read_csv(data_path)
    df = df.dropna(subset=FEATURES + [TARGET])
    print(f"   Training data: {len(df):,} rows, {len(FEATURES)} features")

    X = df[FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    params = {
        "n_estimators": 500,
        "max_depth": 6,
        "learning_rate": 0.05,
        "subsample": 0.8,
        "colsample_bytree": 0.8,
        "reg_alpha": 0.1,
        "reg_lambda": 1.0,
        "random_state": 42,
    }

    # MLflow: log params and metrics only (no artifacts)
    mlflow.set_tracking_uri("http://localhost:5000")
    mlflow.set_experiment("ipl-batsman-score-predictor")

    with mlflow.start_run(run_name="xgboost-v1"):

        mlflow.log_params(params)
        mlflow.log_param("n_features", len(FEATURES))
        mlflow.log_param("n_train", len(X_train))
        mlflow.log_param("n_test", len(X_test))

        # Train
        model = XGBRegressor(**params)
        model.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=100)

        # Evaluate
        y_pred = model.predict(X_test)
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)

        cv_scores = cross_val_score(
            XGBRegressor(**params), X, y,
            cv=5, scoring="neg_mean_absolute_error"
        )
        cv_mae = -cv_scores.mean()

        # Log metrics to MLflow
        mlflow.log_metric("mae", round(mae, 2))
        mlflow.log_metric("rmse", round(rmse, 2))
        mlflow.log_metric("r2", round(r2, 4))
        mlflow.log_metric("cv_mae", round(cv_mae, 2))

        # Save model + artifacts locally
        os.makedirs("models", exist_ok=True)
        os.makedirs("reports", exist_ok=True)
        joblib.dump(model, "models/model.pkl")
        joblib.dump(FEATURES, "models/features.pkl")

        importance = pd.DataFrame({
            "feature": FEATURES,
            "importance": model.feature_importances_
        }).sort_values("importance", ascending=False)
        importance.to_csv("reports/feature_importance.csv", index=False)

        print(f"""
═══════════════════════════════════════════════════
🏏 IPL Batsman Score Predictor — Training Results
═══════════════════════════════════════════════════
  MAE:      {mae:.2f} runs  (avg prediction error)
  RMSE:     {rmse:.2f} runs
  R²:       {r2:.4f}
  CV MAE:   {cv_mae:.2f} runs (5-fold cross-validation)
═══════════════════════════════════════════════════

📊 Top 5 Most Important Features:
{importance.head().to_string(index=False)}

💾 Model saved: models/model.pkl
📊 Metrics logged to MLflow: http://localhost:5000
═══════════════════════════════════════════════════
        """)

    return model, mae


if __name__ == "__main__":
    train()
