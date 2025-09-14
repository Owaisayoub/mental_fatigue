# predict.py
"""
Load model and predict mental state from latest logs.
Usage:
    python predict.py --typing data/typing_log.csv --mouse data/mouse_log.csv
"""

import argparse
import os
import joblib
import pandas as pd
from preprocess import extract_features_from_files

MODEL_FILE = "models/fatigue_model.pkl"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--typing", default="data/typing_log.csv")
    parser.add_argument("--mouse", default="data/mouse_log.csv")
    args = parser.parse_args()

    if not os.path.exists(MODEL_FILE):
        print(f"Model not found at {MODEL_FILE}. Run train_model.py first.")
        return

    clf = joblib.load(MODEL_FILE)
    feats = extract_features_from_files(args.typing, args.mouse)

    train_cols = clf.feature_names_in_ if hasattr(clf, "feature_names_in_") else feats.index.tolist()
    X = pd.DataFrame([feats.reindex(train_cols).fillna(0).values], columns=train_cols)

    prob = clf.predict_proba(X)[0]
    pred = clf.predict(X)[0]
    label_map = {0: "Alert", 1: "Fatigued"}
    print("Prediction:", label_map.get(pred, pred))
    print("Probabilities [Alert, Fatigued]:", prob)


if __name__ == "__main__":
    main()
