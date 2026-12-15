import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "smart_canteen_dataset.csv"
MODEL_PATH = ROOT / "ml" / "canteen_demand_model.pkl"
INFO_PATH = ROOT / "ml" / "model_info.json"

NUMERIC_FEATURES = [
    "week_number",
    "month",
    "year",
    "is_weekend",
    "is_cultural_event",
    "is_technical_event",
    "is_sports_event",
    "is_exam_day",
    "is_placement_day",
    "selling_price",
    "preparation_cost",
    "preparation_time_minutes",
    "shelf_life_hours",
    "food_popularity_score",
    "discount_percentage",
    "ingredient_count",
    "previous_day_demand",
    "previous_7_day_average_demand",
    "previous_30_day_average_demand",
    "previous_week_demand",
    "previous_month_demand",
]
CATEGORICAL_FEATURES = [
    "day_of_week",
    "semester",
    "day",
    "food_id",
    "food_category",
    "cuisine",
    "meal_slot",
    "event_type",
]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


def main() -> None:
    data = pd.read_csv(DATASET)
    data["day"] = data["day"].astype(str)
    data["event_type"] = data["event_type"].fillna("None")

    preprocessor = ColumnTransformer(
        [
            ("num", SimpleImputer(strategy="median"), NUMERIC_FEATURES),
            (
                "cat",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        (
                            "encoder",
                            OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                        ),
                    ]
                ),
                CATEGORICAL_FEATURES,
            ),
        ]
    )
    model = Pipeline(
        [
            ("preprocessor", preprocessor),
            (
                "model",
                HistGradientBoostingRegressor(
                    learning_rate=0.05,
                    max_depth=12,
                    max_iter=250,
                    min_samples_leaf=15,
                    random_state=42,
                ),
            ),
        ]
    )
    model.fit(data[FEATURES], data["true_demand"])
    joblib.dump(model, MODEL_PATH)
    INFO_PATH.write_text(
        json.dumps(
            {
                "model_name": "HistGradientBoostingRegressor",
                "model_version": "2.0",
                "target": "true_demand",
                "algorithm": "HistGradientBoostingRegressor",
                "framework": "scikit-learn",
                "serialization": "joblib",
                "removed_features": [
                    "is_working_day",
                    "is_holiday",
                    "day_type",
                    "holiday_name",
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Trained {len(FEATURES)}-feature model: {MODEL_PATH}")


if __name__ == "__main__":
    main()
