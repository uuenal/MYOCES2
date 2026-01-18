"""
Modul: student.py

Aufgabe:
Stellt einen Studierenden im Online Course Enrollment System (OCES) dar.

Dieses Modul gehört zur Domain-Schicht und enthält nur fachlichen Zustand
und fachliche Regeln.

Was ein Student aus Domain-Sicht „weiß“:
- seine Identität (student_id)
- seinen Namen (für die Anzeige)
- in welchen Kursen er aktuell eingeschrieben ist (als course_id)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import FrozenSet, Set

from MYOCES.domain.errors import AlreadyEnrolledError, NotEnrolledError


@dataclass(slots=True)
class Student:
    """
    Domain-Entity: Student

    Ein Student hat:
    - eine feste Identität (student_id)
    - einen Namen (lesbare Bezeichnung)
    - eine Menge eingeschriebener Kurs-IDs

    Hinweis:
    Die Koordination einer Einschreibung (z. B. Kapazität prüfen) passiert nicht hier.
    Das ist Aufgabe der Application-/Service-Schicht.
    Der Student hält nur seine eigene Sicht konsistent.
    """

    student_id: str
    name: str
    _enrolled_course_ids: Set[str] = field(default_factory=set, repr=False)

    # -----------------------------
    # Abgeleitete Informationen (nur lesen)
    # -----------------------------

    @property
    def enrolled_course_count(self) -> int:
        """Anzahl der Kurse, in denen der Student aktuell eingeschrieben ist."""
        return len(self._enrolled_course_ids)

    def enrolled_course_ids(self) -> FrozenSet[str]:
        """
        Gibt einen unveränderlichen Snapshot der eingeschriebenen Kurs-IDs zurück.

        Warum FrozenSet?
        - Damit externer Code die interne Menge nicht verändern kann.
        - So bleiben die Invarianten des Objekts geschützt.
        """
        return frozenset(self._enrolled_course_ids)

    def is_enrolled_in(self, course_id: str) -> bool:
        """True, wenn der Student im angegebenen Kurs (course_id) eingeschrieben ist."""
        return course_id in self._enrolled_course_ids

    # -----------------------------
    # Domain-Aktionen (schreibende Methoden)
    # -----------------------------

    def add_course(self, course_id: str) -> None:
        """
        Fügt eine Kurseinschreibung aus Sicht des Students hinzu.

        Parameter
        ---------
        course_id:
            ID des Kurses, der hinzugefügt werden soll.

        Raises
        ------
        AlreadyEnrolledError:
            Wenn der Student bereits in diesem Kurs eingeschrieben ist.

        Nachbedingung (bei Erfolg)
        --------------------------
        - course_id ist in `_enrolled_course_ids` enthalten
        - enrolled_course_count erhöht sich um 1

        Wichtig:
        Diese Methode prüft NICHT, ob im Kurs noch Plätze frei sind.
        Die Kapazitätsregel liegt beim Course und wird durch den Service genutzt.
        """
        if course_id in self._enrolled_course_ids:
            raise AlreadyEnrolledError(
                f"Student '{self.student_id}' is already enrolled in course '{course_id}'."
            )

        self._enrolled_course_ids.add(course_id)

    def remove_course(self, course_id: str) -> None:
        """
        Entfernt eine Kurseinschreibung aus Sicht des Students.

        Parameter
        ---------
        course_id:
            ID des Kurses, der entfernt werden soll.

        Raises
        ------
        NotEnrolledError:
            Wenn der Student nicht in diesem Kurs eingeschrieben ist.

        Nachbedingung (bei Erfolg)
        --------------------------
        - course_id ist NICHT mehr in `_enrolled_course_ids` enthalten
        - enrolled_course_count verringert sich um 1
        """
        if course_id not in self._enrolled_course_ids:
            raise NotEnrolledError(
                f"Student '{self.student_id}' is not enrolled in course '{course_id}'."
            )

        self._enrolled_course_ids.remove(course_id)