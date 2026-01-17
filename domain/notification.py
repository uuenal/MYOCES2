"""
Module: notification.py

Responsibility:
Represents a course-related notification within the OCES domain.

A Notification is a domain object that describes:
- what happened (message)
- who should be informed (recipient student IDs)
- optional context (e.g., related course_id)

Important:
This module is part of the Domain Layer:
- No I/O (no print, no email sending)
- No persistence (no database/files)
- No logging configuration

Delivery of notifications is handled by Infrastructure via a NotificationDispatcher.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import FrozenSet, Iterable, Optional


@dataclass(frozen=True, slots=True)
class Notification:
    """
    Domain Object: Notification

    A notification is immutable once created to avoid accidental changes after it
    was dispatched or stored.

    Attributes
    ----------
    message:
        Human-readable message describing the update.
    recipient_student_ids:
        The set of student IDs that should receive this notification.
    created_at_utc:
        Creation timestamp in UTC for traceability.
    course_id:
        Optional reference to the related course.
    """

    message: str
    recipient_student_ids: FrozenSet[str]
    created_at_utc: datetime
    course_id: Optional[str] = None

    @staticmethod
    def create(
        message: str,
        recipient_student_ids: Iterable[str],
        course_id: Optional[str] = None,
    ) -> "Notification":
        """
        Factory method to create a Notification with a current UTC timestamp.

        Parameters
        ----------
        message:
            The content of the notification.
        recipient_student_ids:
            Iterable of student IDs that should be notified.
        course_id:
            Optional ID of the course this notification relates to.

        Returns
        -------
        Notification
            An immutable Notification instance.
        """
        recipients = frozenset(recipient_student_ids)

        return Notification(
            message=message,
            recipient_student_ids=recipients,
            created_at_utc=datetime.now(timezone.utc),
            course_id=course_id,
        )

    def has_recipients(self) -> bool:
        """
        Returns True if this notification has at least one recipient.
        """
        return len(self.recipient_student_ids) > 0
