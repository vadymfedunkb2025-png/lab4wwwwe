import argparse
import csv
import logging
from collections import Counter, defaultdict
from datetime import datetime, time
from pathlib import Path


CRITICAL_RESOURCES = {
    "admin",
    "database",
    "users",
    "config",
    "logs",
    "payments",
    "credentials"
}


def dump_json(obj, indent=4, level=0):
    """Автономна функція для збереження даних у форматі JSON."""
    ind = " " * (indent * level)
    next_ind = " " * (indent * (level + 1))
    
    if obj is None:
        return "null"
    elif isinstance(obj, bool):
        return "true" if obj else "false"
    elif isinstance(obj, (int, float)):
        return str(obj)
    elif isinstance(obj, str):
        escaped = obj.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
        return f'"{escaped}"'
    elif isinstance(obj, list):
        if not obj:
            return "[]"
        items = [next_ind + dump_json(x, indent, level + 1) for x in obj]
        return "[\n" + ",\n".join(items) + "\n" + ind + "]"
    elif isinstance(obj, dict):
        if not obj:
            return "{}"
        items = [
            f'{next_ind}"{k}": {dump_json(v, indent, level + 1)}' 
            for k, v in obj.items()
        ]
        return "{\n" + ",\n".join(items) + "\n" + ind + "}"
    return f'"{str(obj)}"'


def parse_timestamp(value):
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return datetime.strptime(value, "%Y-%m-%d %H:%M:%S")


def is_after_hours(timestamp):
    current_time = timestamp.time()
    return current_time >= time(22, 0) or current_time < time(6, 0)


def is_weekend(timestamp):
    return timestamp.weekday() >= 5


def is_critical_resource(resource):
    resource = resource.lower().strip("/")
    return any(
        critical in resource
        for critical in CRITICAL_RESOURCES
    )


def analyze_activity(log_path, after_hours=True):
    user_activity = defaultdict(list)
    suspicious_events = []
    action_counts = Counter()

    with open(log_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        required_columns = {
            "Timestamp",
            "UserID",
            "Action",
            "Resource",
            "IP"
        }

        if not required_columns.issubset(reader.fieldnames or []):
            raise ValueError(
                "CSV повинен містити колонки: "
                "Timestamp, UserID, Action, Resource, IP"
            )

        for row in reader:
            timestamp = parse_timestamp(row["Timestamp"])
            user_id = row["UserID"]
            action = row["Action"]
            resource = row["Resource"]
            ip = row["IP"]

            event = {
                "Timestamp": timestamp.isoformat(),
                "UserID": user_id,
                "Action": action,
                "Resource": resource,
                "IP": ip
            }

            user_activity[user_id].append(event)
            action_counts[action] += 1

            reasons = []

            if after_hours and is_after_hours(timestamp):
                reasons.append("Активність у неробочий час")

            if is_weekend(timestamp):
                reasons.append("Активність у вихідний день")

            if reasons:
                suspicious_events.append({
                    **event,
                    "Reasons": reasons
                })

    for user_id, events in user_activity.items():
        critical_events = [
            event for event in events
            if is_critical_resource(event["Resource"])
        ]

        if len(critical_events) > 50:
            suspicious_events.append({
                "UserID": user_id,
                "Reasons": [
                    "Масові звернення до критичних ресурсів"
                ],
                "Count": len(critical_events),
                "Events": critical_events
            })

    return {
        "total_events": sum(len(events) for events in user_activity.values()),
        "total_users": len(user_activity),
        "action_statistics": dict(action_counts),
        "suspicious_events": suspicious_events,
        "user_activity": dict(user_activity)
    }


def main():
    parser = argparse.ArgumentParser(
        description="Аналізатор журналів активності користувачів"
    )

    parser.add_argument(
        "--activity-log",
        required=True,
        help="Шлях до CSV-файлу"
    )

    parser.add_argument(
        "--after-hours",
        action="store_true",
        help="Перевіряти активність у неробочий час"
    )

    parser.add_argument(
        "--out-report",
        default="audit_report.json",
        help="Шлях до JSON-звіту"
    )

    parser.add_argument(
        "--log-file",
        default="audit.log",
        help="Шлях до файлу журналювання"
    )

    args = parser.parse_args()

    logging.basicConfig(
        filename=args.log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

    try:
        report = analyze_activity(
            args.activity_log,
            after_hours=args.after_hours
        )

        output_path = Path(args.out_report)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as file:
            file.write(dump_json(report))

        logging.info("Аналіз завершено")
        print("Аналіз завершено")
        print("Усього подій:", report["total_events"])
        print("Користувачів:", report["total_users"])
        print("Підозрілих подій:", len(report["suspicious_events"]))
        print("Звіт збережено:", output_path)

    except (OSError, ValueError, KeyError) as error:
        logging.error("Помилка аналізу: %s", error)
        print("Помилка:", error)


if __name__ == "__main__":
    main()