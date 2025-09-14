# preprocess.py
"""
Feature extraction for typing and mouse logs.

Functions:
- load_typing_log(path)
- load_mouse_log(path)
- extract_typing_features(df_typing)
- extract_mouse_features(df_mouse)
- extract_features_from_files(typing_path, mouse_path) -> pandas.Series
"""

import pandas as pd
import numpy as np
import os
from math import hypot


def load_typing_log(path):
    if not os.path.exists(path):
        return pd.DataFrame(columns=["timestamp","event","key_id"])
    return pd.read_csv(path)


def load_mouse_log(path):
    if not os.path.exists(path):
        return pd.DataFrame(columns=["timestamp","event","x","y","button","click_state","scroll_delta"])
    return pd.read_csv(path)


def extract_typing_features(df):
    features = {}
    if df.empty or len(df) < 2:
        features.update({
            "typing_avg_inter_key": 0.0,
            "typing_std_inter_key": 0.0,
            "typing_avg_hold_time": 0.0,
            "typing_std_hold_time": 0.0,
            "typing_key_count": 0,
        })
        return features

    presses = df[df["event"] == "press"].sort_values("timestamp")
    presses_ts = presses["timestamp"].values
    if len(presses_ts) >= 2:
        inter_key = np.diff(presses_ts)
        features["typing_avg_inter_key"] = float(np.nanmean(inter_key))
        features["typing_std_inter_key"] = float(np.nanstd(inter_key))
    else:
        features["typing_avg_inter_key"] = 0.0
        features["typing_std_inter_key"] = 0.0

    hold_times = []
    df_sorted = df.sort_values("timestamp").reset_index(drop=True)
    last_press_time = None
    last_press_key = None
    for _, row in df_sorted.iterrows():
        if row["event"] == "press":
            last_press_time = row["timestamp"]
            last_press_key = row["key_id"]
        elif row["event"] == "release" and last_press_time is not None:
            ht = row["timestamp"] - last_press_time
            if 0 <= ht < 10:
                hold_times.append(ht)
            last_press_time = None
            last_press_key = None

    if hold_times:
        features["typing_avg_hold_time"] = float(np.mean(hold_times))
        features["typing_std_hold_time"] = float(np.std(hold_times))
    else:
        features["typing_avg_hold_time"] = 0.0
        features["typing_std_hold_time"] = 0.0

    features["typing_key_count"] = int(len(presses_ts))
    return features


def extract_mouse_features(df):
    features = {}
    if df.empty or len(df) < 2:
        features.update({
            "mouse_avg_speed": 0.0,
            "mouse_std_speed": 0.0,
            "mouse_total_distance": 0.0,
            "mouse_move_count": 0,
            "mouse_clicks": 0,
            "mouse_scrolls": 0
        })
        return features

    moves = df[df["event"] == "move"].sort_values("timestamp")
    coords = moves[["timestamp","x","y"]].dropna()
    speeds = []
    total_distance = 0.0
    prev = None
    for _, r in coords.iterrows():
        t, x, y = float(r["timestamp"]), float(r["x"]), float(r["y"])
        if prev is not None:
            dt = t - prev[0]
            if dt > 0:
                dist = hypot(x - prev[1], y - prev[2])
                total_distance += dist
                speeds.append(dist / dt)
        prev = (t, x, y)

    if speeds:
        features["mouse_avg_speed"] = float(np.mean(speeds))
        features["mouse_std_speed"] = float(np.std(speeds))
    else:
        features["mouse_avg_speed"] = 0.0
        features["mouse_std_speed"] = 0.0
    features["mouse_total_distance"] = float(total_distance)
    features["mouse_move_count"] = int(len(coords))

    clicks = df[df["event"] == "click"]
    features["mouse_clicks"] = int(len(clicks))

    scrolls = df[df["event"] == "scroll"]
    features["mouse_scrolls"] = int(len(scrolls))
    return features


def extract_features_from_files(typing_path, mouse_path):
    tdf = load_typing_log(typing_path)
    mdf = load_mouse_log(mouse_path)
    t_feats = extract_typing_features(tdf)
    m_feats = extract_mouse_features(mdf)
    all_feats = {**t_feats, **m_feats}
    return pd.Series(all_feats)


if __name__ == "__main__":
    feats = extract_features_from_files("data/typing_log.csv", "data/mouse_log.csv")
    print(feats.to_frame("value"))
