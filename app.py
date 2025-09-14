# app.py
"""
End-to-end app:
- Launch typing and mouse loggers in parallel
- Wait for typing logger to stop (ESC)
- Then extract features and run prediction
"""

import threading
import time
import sys
from predict import main as predict_main
from preprocess import extract_features_from_files


def run_typing_logger():
    import typing_logger
    typing_logger.main()


def run_mouse_logger():
    import mouse_logger
    mouse_logger.main()


def main():
    print("Starting app. ESC stops typing logger; Ctrl+C stops mouse logger.")
    t_thread = threading.Thread(target=run_typing_logger, daemon=True)
    m_thread = threading.Thread(target=run_mouse_logger, daemon=True)
    t_thread.start()
    m_thread.start()

    while t_thread.is_alive():
        try:
            time.sleep(0.5)
        except KeyboardInterrupt:
            print("KeyboardInterrupt received; stopping.")
            break

    print("Typing logger stopped. If mouse logger still runs, press Ctrl+C.")
    typing_path, mouse_path = "data/typing_log.csv", "data/mouse_log.csv"
    print("Extracting features...")
    feats = extract_features_from_files(typing_path, mouse_path)
    print(feats.to_frame("value"))

    print("Running prediction...")
    sys.argv = ["predict.py", "--typing", typing_path, "--mouse", mouse_path]
    predict_main()


if __name__ == "__main__":
    main()
