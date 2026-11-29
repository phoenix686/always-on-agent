import argparse
import time

from notifier import ConsoleNotifier, Notifier
from storage import get_due_reminders, mark_reminder_completed


def run_once(notifier: Notifier | None = None):
    notifier = notifier or ConsoleNotifier()
    due_reminders = get_due_reminders()

    for reminder in due_reminders:
        notifier.notify(
            "Reminder due",
            f"{reminder['task']} ({reminder['date']} at {reminder['time']})",
        )
        mark_reminder_completed(reminder["id"])

    return len(due_reminders)


def main():
    parser = argparse.ArgumentParser(description="Always On reminder worker")
    parser.add_argument(
        "--once",
        action="store_true",
        help="Check once and exit",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=30,
        help="Seconds between checks in continuous mode",
    )
    args = parser.parse_args()

    if args.once:
        run_once()
        return

    print(
        f"Reminder worker running; checking every {args.interval} seconds. "
        "Press Ctrl+C to stop.",
        flush=True,
    )
    while True:
        run_once()
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
