"""
Module: in_memory_student_repository.py

Responsibility:
In-memory implementation of the StudentRepository port.

This repository stores Student entities in a simple dictionary.
"""

from __future__ import annotations

from typing import Dict, Iterable, Optional

from MYOCES.domain.student import Student
from MYOCES.ports.student_repository import StudentRepository


class InMemoryStudentRepository(StudentRepository):
    """
    Stores Student objects in memory, keyed by student_id.
    """

    def __init__(self) -> None:
        self._students_by_id: Dict[str, Student] = {}

    def get_by_id(self, student_id: str) -> Optional[Student]:
        """
        Return a Student by its ID, or None if not found.
        """
        return self._students_by_id.get(student_id)

    def list_all(self) -> Iterable[Student]:
        """
        Return an iterable of all students.
        """
        return list(self._students_by_id.values())

    def save(self, student: Student) -> None:
        """
        Insert or update a student in the repository.
        """
        self._students_by_id[student.student_id] = student
