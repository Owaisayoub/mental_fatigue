# inspect_features.py
from preprocess import extract_features_from_files

print(extract_features_from_files("data/typing_log.csv", "data/mouse_log.csv"))
