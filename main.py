"""Завдання 1: модель користувача, сеансу, журналу аудиту та облікового запису."""

from __future__ import annotations

import hashlib
import hmac
import os
import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

PBKDF2_ITERATIONS = 200_000
SALT_SIZE_BYTES = 16
SESSION_TIMEOUT_SEC = 900
# Спрощена перевірка: локальна частина починається з літери, 3-64 символи
# (латиниця, цифри, "_"), далі "@" і домен щонайменше з однією крапкою.
EMAIL_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{2,63}@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$")


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User:
    """Користувач із безпечним зберіганням пароля (PBKDF2-HMAC-SHA256 + сіль)."""

    def __init__(
        self, username: str, email: str, role: str, password: str, active: bool = True
    ) -> None:
        self.username = username
        self.email = email  # проходить через setter з валідацією
        self.role = role
        self.active = active
        self.__password_hash = b""
        self.__password_salt = b""
        self.set_password(password)

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        if not isinstance(value, str) or not EMAIL_RE.fullmatch(value):
            raise ValueError(f"Некоректний email: {value!r}")
        self._email = value

    @staticmethod
    def _derive(password: str, salt: bytes) -> bytes:
        return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)

    def set_password(self, password: str) -> None:
        if not isinstance(password, str) or not password:
            raise ValueError("Пароль має бути непорожнім рядком")
        self.__password_salt = os.urandom(SALT_SIZE_BYTES)
        self.__password_hash = self._derive(password, self.__password_salt)

    def check_password(self, password: str) -> bool:
        candidate = self._derive(password, self.__password_salt)
        return hmac.compare_digest(candidate, self.__password_hash)

    def deactivate(self) -> None:
        self.active = False

    def __str__(self) -> str:
        state = "active" if self.active else "inactive"
        return f"User(username={self.username}, email={self.email}, role={self.role}, {state})"


class Admin(User):
    """Адміністратор: користувач + набір дозволів (відношення Is-A)."""

    def __init__(
        self,
        username: str,
        email: str,
        password: str,
        permissions: Iterable[str] | None = None,
        active: bool = True,
    ) -> None:
        super().__init__(username, email, "admin", password, active)
        self.permissions: set[str] = set(permissions) if permissions else set()

    def grant_permission(self, permission: str) -> None:
        self.permissions.add(permission)

    def revoke_permission(self, permission: str) -> None:
        self.permissions.discard(permission)

    def has_permission(self, permission: str) -> bool:
        return permission in self.permissions

    def __str__(self) -> str:
        perms = ", ".join(sorted(self.permissions)) or "none"
        return f"{super().__str__()} permissions=[{perms}]"


class Session:
    """Сеанс користувача; час зберігається в UTC з часовим поясом."""

    def __init__(self, ip: str, login_time: datetime | None = None) -> None:
        self.ip = ip
        self.login_time = login_time or _utcnow()
        self.last_activity = self.login_time

    def touch(self) -> None:
        self.last_activity = _utcnow()

    def is_active(self, timeout_sec: int, now: datetime | None = None) -> bool:
        if timeout_sec <= 0:
            raise ValueError("timeout_sec має бути додатним")
        now = now or _utcnow()
        return now - self.last_activity <= timedelta(seconds=timeout_sec)


@dataclass(frozen=True)
class AuditEntry:
    """Один запис аудиту (незмінний). Паролі сюди не потрапляють."""

    username: str
    action: str
    timestamp: datetime = field(default_factory=_utcnow)


class AuditLog:
    def __init__(self) -> None:
        self.entries: list[AuditEntry] = []

    def add_log(self, username: str, action: str) -> None:
        self.entries.append(AuditEntry(username=username, action=action))

    def show_all(self) -> list[str]:
        lines = [
            f"{e.timestamp.isoformat(timespec='seconds')} | {e.username} | {e.action}"
            for e in self.entries
        ]
        for line in lines:
            print(line)
        return lines


class UserAccount:
    """Композиція (Has-A): User + Session + AuditLog."""

    _ALLOWED_KEYS = {"user": User, "session": (Session, type(None)), "audit": AuditLog}

    def __init__(
        self,
        user: User,
        audit: AuditLog | None = None,
        session: Session | None = None,
    ) -> None:
        self.user = user
        self.audit = audit if audit is not None else AuditLog()
        self.session = session

    def login(self, username: str, password: str, ip: str) -> bool:
        ok = (
            self.user.active
            and username == self.user.username
            and self.user.check_password(password)
        )
        if not ok:
            self.audit.add_log(username, "login_failure")
            return False
        self.session = Session(ip)
        self.session.touch()
        self.audit.add_log(username, "login_success")
        return True

    def is_authenticated(self) -> bool:
        # Лише перевірка: last_activity тут не оновлюється.
        return self.session is not None and self.session.is_active(SESSION_TIMEOUT_SEC)

    def logout(self) -> None:
        if self.session is not None:
            self.audit.add_log(self.user.username, "logout")
            self.session = None

    def __getitem__(self, key: str):
        if key not in self._ALLOWED_KEYS:
            raise KeyError(key)
        return getattr(self, key)

    def __setitem__(self, key: str, value) -> None:
        if key not in self._ALLOWED_KEYS:
            raise KeyError(key)
        if not isinstance(value, self._ALLOWED_KEYS[key]):
            raise TypeError(f"Неправильний тип для {key!r}: {type(value).__name__}")
        setattr(self, key, value)


def run_demo() -> None:
    """Демонстраційний сценарій (викликається лише з main.py demo)."""
    audit = AuditLog()
    user = User("alice_01", "alice_01@example.com", "analyst", "S3cret!pass")
    account = UserAccount(user, audit)
    print("==", user)

    print("== Невдалий вхід:", account.login("alice_01", "wrong", "10.0.0.5"))
    print("== Успішний вхід:", account.login("alice_01", "S3cret!pass", "10.0.0.5"))
    print("== Автентифіковано:", account.is_authenticated())

    user.email = "alice_new@example.org"
    print("== Новий email:", user.email)
    try:
        user.email = "1bad@x"
    except ValueError as exc:
        print("== Помилка валідації:", exc)

    admin = Admin("root_adm", "root_adm@example.com", "AdminPass#1", {"read"})
    admin.grant_permission("write")
    admin.revoke_permission("read")
    print("==", admin, "| has write:", admin.has_permission("write"))

    old = Session("10.0.0.5", _utcnow() - timedelta(seconds=SESSION_TIMEOUT_SEC + 60))
    account["session"] = old
    print("== Після таймауту автентифіковано:", account.is_authenticated())
    for key, value in (("password", 1), ("session", "x")):
        try:
            account[key] = value
        except (KeyError, TypeError) as exc:
            print(f"== {type(exc).__name__}: {exc}")

    account.login("alice_01", "S3cret!pass", "10.0.0.5")
    account.logout()
    print("== Журнал аудиту:")
    audit.show_all()