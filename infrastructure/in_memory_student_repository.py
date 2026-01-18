"""
Modul: in_memory_student_repository.py

Aufgabe:
In-Memory-Implementierung des Ports StudentRepository.

Dieses Repository speichert Student-Objekte in einem einfachen Dictionary.
Das ist ausreichend fuer den Prototypen und vermeidet zusaetzliche Komplexitaet.
"""

from __future__ import annotations

from typing import Dict, Iterable, Optional

from MYOCES.domain.student import Student
from MYOCES.ports.student_repository import StudentRepository


class InMemoryStudentRepository(StudentRepository):
    """
    Speichert Student-Objekte nur im Arbeitsspeicher.

    Technisches Detail:
    - Schluessel ist die student_id.

    Hinweis:
    - Nach dem Beenden des Programms gehen diese Daten verloren.
    """

    def __init__(self) -> None:
        self._students_by_id: Dict[str, Student] = {}

    def get_by_id(self, student_id: str) -> Optional[Student]:
        """
        Gibt einen Studenten anhand seiner ID zurueck.

        Rueckgabe:
        - Student, wenn vorhanden
        - None, wenn die ID nicht existiert
        """
        return self._students_by_id.get(student_id)

    def list_all(self) -> Iterable[Student]:
        """
        Gibt alle aktuell bekannten Studenten zurueck.

        Hinweis:
        - Die Reihenfolge ist nicht garantiert.
        """
        return list(self._students_by_id.values())

    def save(self, student: Student) -> None:
        """
        Speichert einen Studenten.

        Verhalten:
        - Wenn der Student schon existiert, wird er ueberschrieben (Update).
        - Wenn er noch nicht existiert, wird er neu angelegt.
        """
        self._students_by_id[student.student_id] = student
