# train_model.py
"""
Train a fatigue detection model.
- Expects data/training_dataset.csv with features + 'label' column (0=alert,1=fatigued)
- If dataset missing, generates synthetic dataset.
- Saves model to models/fatigue_model.pkl
"""

import os
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
import joblib

DATA_FILE = "data/training_dataset.csv"
MODEL_DIR = "models"
MODEL_FILE = os.path.join(MODEL_DIR, "fatigue_model.pkl")
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs("data", exist_ok=True)


def generate_synthetic_dataset(n=300, seed=42):
    rng = np.random.RandomState(seed)
    rows = []
    for _ in range(n):
        label = rng.binomial(1, 0.4)  # ~40% fatigued
        if label == 0:
            t_avg_inter = rng.normal(0.12, 0.03)
            t_hold = rng.normal(0.05, 0.02)
            key_count = rng.randint(20, 200)
            m_speed = rng.normal(900, 300)
            m_dist = rng.normal(4000, 1500)
            clicks = rng.randint(1, 30)
            scrolls = rng.randint(0, 10)
        else:
            t_avg_inter = rng.normal(0.28, 0.08)
            t_hold = rng.normal(0.12, 0.06)
            key_count = rng.randint(5, 120)
            m_speed = rng.normal(350, 150)
            m_dist = rng.normal(1200, 800)
            clicks = rng.randint(0, 20)
            scrolls = rng.randint(0, 20)

        rows.append({
            "typing_avg_inter_key": max(0.0, t_avg_inter),
            "typing_std_inter_key": abs(rng.normal(0.05, 0.02)),
            "typing_avg_hold_time": max(0.0, t_hold),
            "typing_std_hold_time": abs(rng.normal(0.02, 0.01)),
            "typing_key_count": key_count,
            "mouse_avg_speed": max(0.0, m_speed),
            "mouse_std_speed": abs(rng.normal(200, 80)),
            "mouse_total_distance": max(0.0, m_dist),
            "mouse_move_count": rng.randint(10, 1000),
            "mouse_clicks": clicks,
            "mouse_scrolls": scrolls,
            "label": label
        })
    return pd.DataFrame(rows)


def main():
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE)
        print(f"Loaded training data from {DATA_FILE} ({len(df)} rows).")
    else:
        print("No training data found. Generating synthetic dataset.")
        df = generate_synthetic_dataset(n=400)
        df.to_csv(DATA_FILE, index=False)
        print(f"Synthetic dataset saved to {DATA_FILE}")

    X = df.drop(columns=["label"])
    y = df["label"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2,
                                                        random_state=42, stratify=y)

    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)

    preds = clf.predict(X_test)
    print("Accuracy:", accuracy_score(y_test, preds))
    print("Confusion matrix:\n", confusion_matrix(y_test, preds))
    print("Report:\n", classification_report(y_test, preds))

    joblib.dump(clf, MODEL_FILE)
    print(f"Model saved to {MODEL_FILE}")


if __name__ == "__main__":
    main()
