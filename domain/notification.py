"""
Modul: notification.py

Aufgabe:
Stellt eine kursbezogene Benachrichtigung innerhalb der Domain von OCES dar.

Eine Notification beschreibt:
- was passiert ist (message)
- wer informiert werden soll (recipient_student_ids)
- optional den Bezug zum Kurs (course_id)
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import FrozenSet, Iterable, Optional


@dataclass(frozen=True, slots=True)
class Notification:
    """
    Domain-Objekt: Notification

    Eine Notification ist nach der Erstellung unveränderlich. So vermeiden wir,
    dass sich Inhalte nach dem Versenden oder Speichern noch unbemerkt ändern.

    Attribute
    ---------
    message:
        Text der Benachrichtigung.
    recipient_student_ids:
        Menge der Student-IDs, die die Nachricht erhalten sollen.
    created_at_utc:
        Erstellungszeitpunkt in UTC (für Nachvollziehbarkeit).
    course_id:
        Optionaler Verweis auf den betroffenen Kurs.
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
        Factory-Methode: erzeugt eine Notification mit aktuellem UTC-Zeitstempel.

        Parameter
        ---------
        message:
            Inhalt der Benachrichtigung.
        recipient_student_ids:
            Iterable von Student-IDs, die informiert werden sollen.
        course_id:
            Optional: Kurs-ID, auf die sich die Nachricht bezieht.

        Rückgabewert
        ------------
        Notification
            Unveränderliche Notification-Instanz.
        """
        recipients = frozenset(recipient_student_ids)

        return Notification(
            message=message,
            recipient_student_ids=recipients,
            created_at_utc=datetime.now(timezone.utc),
            course_id=course_id,
        )

    def has_recipients(self) -> bool:
        """True, wenn mindestens ein Empfänger vorhanden ist."""
        return len(self.recipient_student_ids) > 0