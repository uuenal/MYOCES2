"""
Module: console_notification_dispatcher.py

Responsibility:
Console-based implementation of NotificationDispatcher.

Important design note:
- The Domain Layer only models Notification as data.
- This dispatcher is an Infrastructure detail that delivers a Notification by printing it.
- This is acceptable because:
  - Notifications are required as a mechanism,
  - but no real email/push channel is required in the Must-Have scope.

Later, we can replace this dispatcher with EmailNotificationDispatcher, etc.
"""

from __future__ import annotations

import logging

from MYOCES.domain.notification import Notification
from MYOCES.ports.notification_dispatcher import NotificationDispatcher


class ConsoleNotificationDispatcher(NotificationDispatcher):
    """
    Dispatches notifications by writing them to the console (stdout).

    Logging:
    - We also log at INFO level so it appears in logs even if stdout is not captured.
    """

    def __init__(self) -> None:
        self._logger = logging.getLogger(self.__class__.__name__)

    def dispatch(self, notification: Notification) -> None:
        """
        Print a notification to the console.

        Note:
        - We keep formatting simple and readable for a CLI context.
        """
        if not notification.has_recipients():
            self._logger.info("Notification ignored because it has no recipients.")
            return

        # Console output (allowed here because this is Infrastructure).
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
