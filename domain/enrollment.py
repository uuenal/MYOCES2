"""
Module: enrollment.py

Responsibility:
Represents the enrollment relationship between a Student and a Course.

Why do we model Enrollment explicitly?
- It makes the domain concept "Student is enrolled in Course" a first-class object.
- It keeps Student and Course lean (SRP) and supports later extensions (OCP),
  e.g., waitlists, timestamps, enrollment statuses, priorities.

This module is part of the Domain Layer:
- No I/O, no persistence, no service orchestration.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True, slots=True)
class Enrollment:
    """
    Domain Entity/Relation: Enrollment

    An Enrollment connects:
    - one student_id
    - one course_id

    Design choices:
    - frozen=True: Enrollment objects are immutable once created.
      This makes them safe to use as keys in sets/dicts and simplifies reasoning.
    - created_at_utc: stored for traceability (useful for debugging and later features),
      but not required for the must-have functionality.
    """

    student_id: str
    course_id: str
    created_at_utc: datetime

    @staticmethod
    def create(student_id: str, course_id: str) -> "Enrollment":
        """
        Factory method to create a new Enrollment with a current UTC timestamp.

        Why a factory method?
        - Keeps creation logic in one place.
        - Avoids duplicating datetime.now(...) in multiple layers.
        - Makes it easy to later change how timestamps are generated.

        Parameters
        ----------
        student_id:
            The student's unique identifier.
        course_id:
            The course's unique identifier.

        Returns
        -------
        Enrollment
            An immutable Enrollment instance with a UTC creation timestamp.
        """
        return Enrollment(
            student_id=student_id,
            course_id=course_id,
            created_at_utc=datetime.now(timezone.utc),
        )

    def key(self) -> tuple[str, str]:
        """
        Returns the logical identity key of an enrollment.

        This is helpful if repositories want to store enrollments by a compound key:
            (student_id, course_id)
        """
        return (self.student_id, self.course_id)
