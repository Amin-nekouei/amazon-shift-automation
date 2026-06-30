import json
import os
import time
from bot import run_bot, send_telegram_message


def load_config():
    base = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(base, "job_config.json"), "r") as f:
        return json.load(f)


def status_callback(message):
    print(message)
    send_telegram_message(message)


def main():
    config = load_config()
    locations = config["locations"]
    preferences = config.get("preferences", {})

    if not locations:
        status_callback("No locations configured in job_config.json.")
        return

    status_callback("Bot started — searching all configured locations...")

    for location_config in locations:
        success = run_bot(
            location_config=location_config,
            preferences=preferences,
            status_callback=status_callback,
        )
        if success:
            status_callback("Shift booked successfully! Chrome will stay open. Press Ctrl+C to close.")
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                break


if __name__ == "__main__":
    main()
