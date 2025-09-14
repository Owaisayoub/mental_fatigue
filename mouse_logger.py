# mouse_logger.py
"""
Mouse logger: records timestamped mouse move events (x,y), clicks, and scrolls.
Stop with Ctrl+C to save (or let app.py control lifecycle).
"""

import csv
import os
import time
from pynput import mouse

OUT_DIR = "data"
OUT_FILE = os.path.join(OUT_DIR, "mouse_log.csv")
os.makedirs(OUT_DIR, exist_ok=True)

rows = []  # timestamp,event_type,x,y,button,dx,dy (dx/dy only for scroll)


def on_move(x, y):
    rows.append((time.time(), "move", x, y, "", "", ""))


def on_click(x, y, button, pressed):
    rows.append((time.time(), "click", x, y, str(button), "pressed" if pressed else "released", ""))


def on_scroll(x, y, dx, dy):
    rows.append((time.time(), "scroll", x, y, "", "", f"{dx},{dy}"))


def main():
    print("Starting mouse logger. Press Ctrl+C to stop and save.")
    listener = mouse.Listener(on_move=on_move, on_click=on_click, on_scroll=on_scroll)
    listener.start()
    try:
        while True:
            time.sleep(0.5)
    except KeyboardInterrupt:
        listener.stop()
    # Save
    with open(OUT_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "event", "x", "y", "button", "click_state", "scroll_delta"])
        for r in rows:
            writer.writerow(r)
    print(f"Mouse log saved to {OUT_FILE} ({len(rows)} events).")


if __name__ == "__main__":
    main()
