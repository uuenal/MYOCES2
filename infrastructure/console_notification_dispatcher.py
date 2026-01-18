"""
Modul: console_notification_dispatcher.py

Aufgabe:
Konsolen-Implementierung des NotificationDispatcher.

Wichtiger Hinweis zum Design:
- Die Domain-Schicht modelliert Notifications nur als Datenobjekt.
- Das "Verschicken" der Nachricht ist ein technisches Detail und liegt deshalb in der Infrastructure.
- Fuer die Muss-Funktionen reicht es aus, die Nachricht in der Konsole auszugeben.

Spaeter koennte man diesen Dispatcher ersetzen (z. B. durch E-Mail), ohne den Service-Code anzufassen.
"""

from __future__ import annotations

import logging

from MYOCES.domain.notification import Notification
from MYOCES.ports.notification_dispatcher import NotificationDispatcher


class ConsoleNotificationDispatcher(NotificationDispatcher):
    """
    Gibt Notifications in der Konsole aus (stdout).

    Logging:
    - Zusaetzlich wird auf INFO geloggt, damit man es auch in Log-Dateien sehen kann,
      falls die Konsole nicht mitgeschnitten wird.
    """

    def __init__(self) -> None:
        self._logger = logging.getLogger(self.__class__.__name__)

    def dispatch(self, notification: Notification) -> None:
        """
        Gibt eine Notification aus.
        """
        if not notification.has_recipients():
            self._logger.info("Notification ignored because it has no recipients.")
            return

        # Konsolen-Ausgabe ist hier erlaubt, weil es Infrastructure ist.
        print("=== NOTIFICATION ===")
        if notification.course_id is not None:
            print(f"Course: {notification.course_id}")
        print(f"Time (UTC): {notification.created_at_utc.isoformat()}")
        print(f"Recipients: {', '.join(sorted(notification.recipient_student_ids))}")
        print(f"Message: {notification.message}")
        print("====================")

        self._logger.info(
            "Dispatched notification to %d recipients (course_id=%s).",
            len(notification.recipient_student_ids),
            notification.course_id,
        )