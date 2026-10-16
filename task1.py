import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass, field


class User:
    def __init__(self, user_id, username, email, password):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.salt = secrets.token_bytes(16)
        self.password_hash = self._hash_password(password)

    def _hash_password(self, password):
        return hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            self.salt,
            100000
        )

    def verify_password(self, password):
        return self.password_hash == hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            self.salt,
            100000
        )

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        if "@" not in value or "." not in value.split("@")[-1]:
            raise ValueError("Некоректна електронна пошта")
        self._email = value

    def __str__(self):
        return f"{self.username} ({self.email})"


class Admin(User):
    def __init__(self, user_id, username, email, password, permissions=None):
        super().__init__(user_id, username, email, password)
        self.permissions = permissions or []

    def has_permission(self, permission):
        return permission in self.permissions

    def add_permission(self, permission):
        if permission not in self.permissions:
            self.permissions.append(permission)


class Session:
    def __init__(self, user_id, timeout_minutes=30):
        self.user_id = user_id
        self.created_at = datetime.now(timezone.utc)
        self.last_activity = self.created_at
        self.timeout_minutes = timeout_minutes
        self.active = True

    def update_activity(self):
        self.last_activity = datetime.now(timezone.utc)

    def is_expired(self):
        return (
            datetime.now(timezone.utc) - self.last_activity
            > timedelta(minutes=self.timeout_minutes)
        )

    def close(self):
        self.active = False


@dataclass
class AuditLog:
    user_id: str
    action: str
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    details: str = ""

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "action": self.action,
            "timestamp": self.timestamp,
            "details": self.details
        }


class UserAccount:
    def __init__(self, user):
        self.user = user
        self.session = None
        self.audit_logs = []

    def login(self, password):
        if self.user.verify_password(password):
            self.session = Session(self.user.user_id)
            self.audit_logs.append(
                AuditLog(self.user.user_id, "login", details="Успішний вхід")
            )
            return True

        self.audit_logs.append(
            AuditLog(self.user.user_id, "failed_login", details="Невірний пароль")
        )
        return False

    def logout(self):
        if self.session and self.session.active:
            self.session.close()
            self.audit_logs.append(
                AuditLog(self.user.user_id, "logout", details="Вихід із системи")
            )
            self.session = None

    def __getitem__(self, key):
        return getattr(self.user, key)

    def __setitem__(self, key, value):
        setattr(self.user, key, value)


if __name__ == "__main__":
    user = User("1", "vadym", "vadym@example.com", "Password123!")
    account = UserAccount(user)

    print("Користувач:", user)
    print("Авторизація:", account.login("Password123!"))
    print("Журнал:", [log.to_dict() for log in account.audit_logs])

    account.logout()

    admin = Admin(
        "2",
        "admin",
        "admin@example.com",
        "Admin123!",
        ["read_logs", "manage_users"]
    )

    print("Адміністратор:", admin)
    print("Дозвіл read_logs:", admin.has_permission("read_logs"))