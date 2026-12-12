"""
train_models.py
---------------
Step 2 of the pipeline: train, evaluate and persist the ML models.

    python scripts/train_models.py

Outputs
    models/rating_regressor.joblib
    models/mode_classifier.joblib
    models/recommender.joblib
    models/model_metrics.json   (read by the Streamlit app and the PDF report)
"""
import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import joblib                                                   # noqa: E402
import pandas as pd                                             # noqa: E402

from src.config import MODEL_DIR, PROCESSED_DIR                 # noqa: E402
from src.ml_models import (save_bundle, train_mode_classifier,  # noqa: E402
                           train_rating_regressor)
from src.recommender import HybridRecommender                   # noqa: E402


def main() -> None:
    master = pd.read_csv(PROCESSED_DIR / "master_visits.csv", parse_dates=["VisitDate"])
    items = pd.read_csv(PROCESSED_DIR / "dim_attraction.csv")

    print("Training rating regressor …")
    reg = train_rating_regressor(master)
    save_bundle(reg, "rating_regressor")

    print("Training visit-mode classifier …")
    clf = train_mode_classifier(master)
    save_bundle(clf, "mode_classifier")

    print("Fitting hybrid recommender …")
    rec = HybridRecommender().fit(master, items)
    rec_metrics = {"HitRate@3": rec.hit_rate(3), "Popularity_HitRate@3": rec.popularity_hit_rate(3)}
    rec.master = None                       # don't pickle 50k rows twice; app re-attaches
    joblib.dump(rec, MODEL_DIR / "recommender.joblib")

    metrics = {"regression": reg["metrics"], "classification": clf["metrics"],
               "recommender": rec_metrics}
    (MODEL_DIR / "model_metrics.json").write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
