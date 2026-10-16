"""Головний модуль запуску утиліти."""

import argparse
import sys
from pathlib import Path

from task1 import Admin, User, UserAccount
from task2 import analyze_user_activity


def run_demo():
    print("=== ДЕМОНСТРАЦІЯ ЗАВДАННЯ 1 (ООП) ===")

    print("\n1. Створення користувача...")
    user = User(username="j_smith", email="john.smith@company.com")
    user.set_password("SecureP@ss123")
    print(f"Створено: {user}")

    print("\n2. Перевірка валідації email...")
    try:
        user.email = "bad_email_at_domain.com"
    except ValueError as e:
        print(f"Перехоплено помилку: {e}")

    print("\n3. Створення адміністратора...")
    admin = Admin(
        username="admin_alex",
        email="alex.admin@company.com",
        permissions=["READ", "WRITE"],
    )
    admin.grant_permission("DELETE")
    print(admin)

    print("\n4. Створення облікового запису та вхід...")
    account = UserAccount(user=user)

    login_fail = account.login("j_smith", "WrongPassword", ip="192.168.1.50")
    print(f"Невдалий вхід: success={login_fail}")

    login_ok = account.login("j_smith", "SecureP@ss123", ip="192.168.1.50")
    print(f"Успішний вхід: success={login_ok}")
    print(f"Авторизований? {account.is_authenticated()}")

    print("\n5. Доступ через account['user']:")
    print(f"Користувач: {account['user']}")

    print("\n6. Вихід з системи (logout)...")
    account.logout()
    print(f"Авторизований після logout? {account.is_authenticated()}")

    print("\n7. Записи аудиту (AuditLog):")
    for log_entry in account["audit_log"].show_all():
        print(f"  {log_entry}")


def main():
    parser = argparse.ArgumentParser(description="CLI-утиліта Лабораторної роботи №2")
    subparsers = parser.add_subparsers(
        dest="command", help="Доступні команди: demo, analyze"
    )

    subparsers.add_parser("demo", help="Запустити демонстрацію ООП Завдання 1")

    analyze_parser = subparsers.add_parser("analyze", help="Аналіз активності користувачів")
    analyze_parser.add_argument(
        "--activity-log",
        type=Path,
        default=Path("data/user_activity.csv"),
        help="Шлях до вхідного CSV логу",
    )
    analyze_parser.add_argument(
        "--after-hours",
        action="store_true",
        help="Аналізувати тільки події позаробочого часу",
    )
    analyze_parser.add_argument(
        "--out-report",
        type=Path,
        default=Path("data/off_hours_audit.json"),
        help="Шлях для збереження JSON-звіту",
    )
    analyze_parser.add_argument(
        "--log-file",
        type=Path,
        default=None,
        help="Шлях до текстового файлу логування",
    )

    args = parser.parse_args()

    if args.command == "demo":
        run_demo()
    elif args.command == "analyze":
        analyze_user_activity(
            activity_log=args.activity_log,
            out_report=args.out_report,
            after_hours_only=args.after_hours,
            log_file=args.log_file,
        )
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()