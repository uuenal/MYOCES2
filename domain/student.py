"""
Module: student.py

Responsibility:
Represents a student within the Online Course Enrollment System (OCES).

This module is part of the Domain Layer and contains ONLY domain state and domain rules.

What a Student knows (Domain perspective):
- its identity (student_id)
- its name (optional meta information)
- which courses the student is currently enrolled in (by course_id)

What a Student does NOT do:
- No I/O (no print, no input)
- No persistence (no file/database access)
- No logging configuration
- No orchestration of use-cases (that belongs to the Service Layer)

Design decision:
We store only course IDs (strings) instead of full Course objects to keep the domain
loosely coupled and easy to test.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import FrozenSet, Set

from MYOCES.domain.errors import AlreadyEnrolledError, NotEnrolledError


@dataclass(slots=True)
class Student:
    """
    Domain Entity: Student

    A Student has:
    - a stable identity (student_id)
    - a name (human-readable label)
    - a set of enrolled course IDs

    Note:
    Enrollment coordination (checking course capacity etc.) is NOT done here.
    That is the job of the Application/Service Layer.
    The Student only maintains its own perspective consistently.
    """

    student_id: str
    name: str
    _enrolled_course_ids: Set[str] = field(default_factory=set, repr=False)

    # -----------------------------
    # Read-only derived information
    # -----------------------------

    @property
    def enrolled_course_count(self) -> int:
        """
        Returns the number of courses the student is currently enrolled in.
        """
        return len(self._enrolled_course_ids)

    def enrolled_course_ids(self) -> FrozenSet[str]:
        """
        Returns an immutable snapshot of enrolled course IDs.

        We return a FrozenSet to prevent external mutation and keep invariants protected.
        """
        return frozenset(self._enrolled_course_ids)

    def is_enrolled_in(self, course_id: str) -> bool:
        """
        Returns True if the student is enrolled in the given course_id.
        """
        return course_id in self._enrolled_course_ids

    # -----------------------------
    # Domain actions (write methods)
    # -----------------------------

    def add_course(self, course_id: str) -> None:
        """
        Add a course enrollment to the student (student perspective).

        Parameters
        ----------
        course_id:
            The ID of the course to add.

        Raises
        ------
        AlreadyEnrolledError:
            If the student is already enrolled in this course.

        Postcondition (if successful)
        -----------------------------
        - course_id is contained in `_enrolled_course_ids`
        - enrolled_course_count increased by 1

        Important
        ---------
        This method does NOT check course capacity.
        Capacity rules belong to Course (domain) + EnrollmentService (orchestration).
        """
        if course_id in self._enrolled_course_ids:
            raise AlreadyEnrolledError(
                f"Student '{self.student_id}' is already enrolled in course '{course_id}'."
            )

        self._enrolled_course_ids.add(course_id)

    def remove_course(self, course_id: str) -> None:
        """
        Remove a course enrollment from the student (student perspective).

        Parameters
        ----------
        course_id:
            The ID of the course to remove.

        Raises
        ------
        NotEnrolledError:
            If the student is not enrolled in this course.

        Postcondition (if successful)
        -----------------------------
        - course_id is NOT contained in `_enrolled_course_ids`
        - enrolled_course_count decreased by 1
        """
        if course_id not in self._enrolled_course_ids:
            raise NotEnrolledError(
                f"Student '{self.student_id}' is not enrolled in course '{course_id}'."
            )

        self._enrolled_course_ids.remove(course_id)
