"""
Modul: enrollment.py

Aufgabe:
Stellt die Einschreibung (Enrollment) als Beziehung zwischen Student und Kurs dar.

Warum modellieren wir Enrollment als eigenes Objekt?
- Das Domain-Konzept „Student ist in Kurs eingeschrieben“ wird dadurch eindeutig.
- Student und Course bleiben schlank (SRP) und können später einfacher erweitert werden
  (OCP), z. B. um Wartelisten, Zeitstempel, Status oder Prioritäten.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True, slots=True)
class Enrollment:
    """
    Domain-Objekt/Beziehung: Enrollment

    Ein Enrollment verbindet:
    - eine student_id
    - eine course_id
    """

    student_id: str
    course_id: str
    created_at_utc: datetime

    @staticmethod
    def create(student_id: str, course_id: str) -> "Enrollment":
        """
        Factory-Methode: erstellt ein neues Enrollment mit aktuellem UTC-Zeitstempel.

        Warum eine Factory-Methode?
        - Erzeugungslogik liegt an einer Stelle.
        - Wir vermeiden mehrfaches `datetime.now(...)` an verschiedenen Stellen.
        - Wenn sich später etwas an der Zeitstempel-Logik ändert, ist das zentral.

        Parameter
        ---------
        student_id:
            Eindeutige Kennung des Studierenden.
        course_id:
            Eindeutige Kennung des Kurses.

        Rückgabe
        --------
        Enrollment
            Unveränderliches Enrollment-Objekt mit UTC-Zeitstempel.
        """
        return Enrollment(
            student_id=student_id,
            course_id=course_id,
            created_at_utc=datetime.now(timezone.utc),
        )

    def key(self) -> tuple[str, str]:
        """
        Gibt den logischen Schlüssel eines Enrollments zurück.

        Das ist hilfreich, wenn ein Repository Enrollments über einen zusammengesetzten
        Schlüssel speichern möchte:
            (student_id, course_id)
        """
        return (self.student_id, self.course_id)