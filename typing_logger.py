# typing_logger.py
"""
Typing logger that records timestamps and non-textual key identifiers.

Privacy note: this intentionally does NOT save the typed characters' content;
it only stores key identifiers and timestamps required for timing features.
Press ESC to stop and save.
"""

import csv
import os
import time
from pynput import keyboard

OUT_DIR = "data"
OUT_FILE = os.path.join(OUT_DIR, "typing_log.csv")

# Ensure output dir exists
os.makedirs(OUT_DIR, exist_ok=True)

rows = []  # each row: timestamp, event (press/release), key_id


def key_id_from_key(key):
    # Try to return stable identifier without revealing textual content.
    try:
        # SpecialKey or KeyCode
        if hasattr(key, "vk"):
            return f"vk_{key.vk}"
        if hasattr(key, "char") and key.char is not None:
            # we do NOT store char itself; store category 'char'
            return "char"
        return str(key)
    except Exception:
        return "unknown"


def on_press(key):
    ts = time.time()
    rows.append((ts, "press", key_id_from_key(key)))
    # stop on ESC
    if key == keyboard.Key.esc:
        return False


def on_release(key):
    ts = time.time()
    rows.append((ts, "release", key_id_from_key(key)))


def main():
    print("Starting typing logger. Press ESC to stop and save.")
    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        listener.join()

    # Save CSV
    with open(OUT_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "event", "key_id"])
        for r in rows:
            writer.writerow(r)
    print(f"Typing log saved to {OUT_FILE} ({len(rows)} events).")


if __name__ == "__main__":
    main()
