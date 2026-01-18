"""
Modul: course.py

Aufgabe:
Stellt einen Kurs im Online Course Enrollment System (OCES) dar.

Dieses Modul gehört zur Domain-Schicht und enthält nur fachliche Logik, z. B.:
- Kapazitätsregeln (kein Überbuchen)
- wer aktuell eingeschrieben ist (Student-IDs)
- Berechnung freier Plätze
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import FrozenSet, Set

from MYOCES.domain.errors import (
    AlreadyEnrolledError,
    CourseFullError,
    InvalidCapacityError,
    InvalidCourseDataError,
    NotEnrolledError,
)


@dataclass(slots=True)
class Course:
    """
    Domain-Entity: Course

    Ein Kurs hat:
    - eine feste Identität (course_id)
    - eine maximale Kapazität (max_capacity)
    - eine Menge eingeschriebener Student-IDs

    Zentrale Garantien (Kernanforderungen):
    - Der Kurs darf nie überbucht werden.
    - Ausschreiben muss korrekt einen Platz freigeben.

    Design-Hinweis:
    Im Kurs speichern wir nur `student_id` Werte (Strings). Dadurch bleibt die Domain
    lose gekoppelt und wir müssen hier keine vollständigen Student-Objekte kennen.
    """

    course_id: str
    title: str
    start_date: date
    max_capacity: int
    _enrolled_student_ids: Set[str] = field(default_factory=set, repr=False)

    def __post_init__(self) -> None:
        """
        Prüft Invarianten direkt nach dem Erstellen ("fail fast").

        Invarianten:
        - max_capacity muss eine positive ganze Zahl sein.
        - Die aktuelle Belegung darf max_capacity nicht überschreiten (Sicherheitscheck).
        """
        if not isinstance(self.max_capacity, int):
            raise InvalidCapacityError(
                f"max_capacity must be an int, got {type(self.max_capacity).__name__}"
            )

        if self.max_capacity <= 0:
            raise InvalidCapacityError(
                f"max_capacity must be > 0, got {self.max_capacity}"
            )

        if len(self._enrolled_student_ids) > self.max_capacity:
            # Sollte im Normalfall nicht passieren, aber wir schützen die Invariante.
            raise InvalidCapacityError(
                "Initial enrollment exceeds max_capacity. "
                f"enrolled={len(self._enrolled_student_ids)} capacity={self.max_capacity}"
            )

        if not isinstance(self.start_date, date):
            raise InvalidCourseDataError(
                "start_date must be a datetime.date instance. "
                f"Got {type(self.start_date).__name__}."
            )

        if not self.title.strip():
            raise InvalidCourseDataError("Course title must not be empty.")

    # -----------------------------
    # Abgeleitete Informationen (nur lesen)
    # -----------------------------

    @property
    def enrolled_count(self) -> int:
        """
        Anzahl der aktuell eingeschriebenen Studierenden.

        Als Property ist es im Code leichter zu lesen und wir vermeiden, dass überall
        direkt `len(...)` verwendet wird.
        """
        return len(self._enrolled_student_ids)

    @property
    def free_seats(self) -> int:
        """
        Gibt zurück, wie viele freie Plätze im Kurs noch verfügbar sind.

        Abgeleitete Größe:
            free_seats = max_capacity - enrolled_count

        Garantie:
        Dieser Wert wird nicht negativ, solange die Invarianten eingehalten werden.
        """
        return self.max_capacity - self.enrolled_count

    def is_full(self) -> bool:
        """True, wenn der Kurs keine freien Plätze mehr hat."""
        return self.enrolled_count >= self.max_capacity

    def enrolled_student_ids(self) -> FrozenSet[str]:
        """
        Gibt einen unveränderlichen Snapshot der eingeschriebenen Student-IDs zurück.

        Warum nicht die interne Menge direkt zurückgeben?
        - Damit andere Teile des Programms die Menge nicht aus Versehen verändern.
        - Der Kurs bleibt selbst dafür verantwortlich, konsistent zu bleiben.
        """
        return frozenset(self._enrolled_student_ids)

    # -----------------------------
    # Fachliche Aktionen (schreibende Methoden)
    # -----------------------------

    def add_student(self, student_id: str) -> None:
        """
        Schreibt einen Studierenden in diesen Kurs ein.

        Parameter
        ---------
        student_id:
            Die ID des Studierenden.

        Raises
        ------
        AlreadyEnrolledError:
            Wenn der Studierende bereits eingeschrieben ist.
        CourseFullError:
            Wenn der Kurs voll ist.

        Nachbedingung (bei Erfolg)
        --------------------------
        - student_id ist in `_enrolled_student_ids` enthalten
        - enrolled_count steigt um 1
        - free_seats sinkt um 1

        """
        if student_id in self._enrolled_student_ids:
            raise AlreadyEnrolledError(
                f"Student '{student_id}' is already enrolled in course '{self.course_id}'."
            )

        if self.is_full():
            raise CourseFullError(
                f"Course '{self.course_id}' is full "
                f"(capacity={self.max_capacity}, enrolled={self.enrolled_count})."
            )

        self._enrolled_student_ids.add(student_id)

    def remove_student(self, student_id: str) -> None:
        """
        Schreibt einen Studierenden aus diesem Kurs aus.

        Parameter
        ---------
        student_id:
            Die ID des Studierenden.

        Raises
        ------
        NotEnrolledError:
            Wenn der Studierende in diesem Kurs nicht eingeschrieben ist.

        Nachbedingung (bei Erfolg)
        --------------------------
        - student_id ist NICHT mehr in `_enrolled_student_ids` enthalten
        - enrolled_count sinkt um 1
        - free_seats steigt um 1
        """
        if student_id not in self._enrolled_student_ids:
            raise NotEnrolledError(
                f"Student '{student_id}' is not enrolled in course '{self.course_id}'."
            )

        self._enrolled_student_ids.remove(student_id)
    # -----------------------------
    # Admin-driven updates
    # -----------------------------

    def update_title(self, new_title: str) -> None:
        """Update the course title.

        This is a domain-level state change. Authorization (who is allowed to
        call this) is handled in the UI/Application layer.
        """
        cleaned = new_title.strip()
        if not cleaned:
            raise InvalidCourseDataError("Course title must not be empty.")
        self.title = cleaned

    def update_start_date(self, new_start_date: date) -> None:
        """Update the course start date.

        A course must always have a start date.
        """
        if not isinstance(new_start_date, date):
            raise InvalidCourseDataError("new_start_date must be a datetime.date instance.")
        self.start_date = new_start_date
