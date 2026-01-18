"""
Modul: in_memory_course_repository.py

Aufgabe:
In-Memory-Implementierung des Ports CourseRepository.

Warum In-Memory?
- In der Aufgabenstellung ist keine Datenbank gefordert.
- Das System bleibt dadurch bewusst einfach und fokussiert auf die Muss-Funktionen.
- Es ist leicht zu testen und kann spaeter durch eine andere Speicherung ersetzt werden.

Hinweis:
Diese Datei gehoert zur Infrastructure-Schicht.
Hier sind technische Details erlaubt (z. B. ein Dictionary als Speicher).
"""

from __future__ import annotations

from typing import Dict, Iterable, Optional

from MYOCES.domain.course import Course
from MYOCES.ports.course_repository import CourseRepository


class InMemoryCourseRepository(CourseRepository):
    """
    Speichert Course-Objekte nur im Arbeitsspeicher.

    Technisches Detail:
    - Kurse werden ueber ihre course_id in einem Dictionary abgelegt.

    Wichtig:
    - Nach Programmende sind die Daten weg (keine Persistenz).
      Das ist hier ein bewusster Kompromiss fuer ein kleines Studienprojekt.
    """

    def __init__(self) -> None:
        self._courses_by_id: Dict[str, Course] = {}

    def get_by_id(self, course_id: str) -> Optional[Course]:
        """
        Gibt einen Kurs anhand seiner ID zurueck.

        Rueckgabe:
        - Course, wenn vorhanden
        - None, wenn die ID nicht existiert
        """
        return self._courses_by_id.get(course_id)

    def list_all(self) -> Iterable[Course]:
        """
        Gibt alle aktuell bekannten Kurse zurueck.

        Hinweis:
        - Die Reihenfolge ist nicht garantiert.
        """
        return list(self._courses_by_id.values())

    def save(self, course: Course) -> None:
        """
        Speichert einen Kurs.

        Verhalten:
        - Wenn der Kurs schon existiert, wird er ueberschrieben (Update).
        - Wenn er noch nicht existiert, wird er neu angelegt.
        """
        self._courses_by_id[course.course_id] = course

    def delete_by_id(self, course_id: str) -> None:
        """Delete a course by its ID.

        If the course does not exist, do nothing.
        """
        self._courses_by_id.pop(course_id, None)
