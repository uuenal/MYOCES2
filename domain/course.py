"""
Module: course.py

Responsibility:
Represents a course offering within the Online Course Enrollment System (OCES).

This module is part of the Domain Layer and contains ONLY domain logic:
- Capacity rules (no overbooking)
- Enrollment membership (who is enrolled)
- Seat availability calculations

Forbidden in this module:
- Any I/O (no print, no input)
- Any persistence (no file/database access)
- Any CLI/UI code
- Any logging configuration (logging happens in higher layers)

Why so strict?
To keep the domain logic:
- deterministic
- easy to unit test
- independent from infrastructure details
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
    Domain Entity: Course

    A Course has:
    - a stable identity (course_id)
    - a maximum capacity (max_capacity)
    - a set of enrolled student IDs

    Key guarantees (core requirements):
    - The course must never be overbooked.
    - Withdrawing must free a seat correctly.

    Design note:
    We store only `student_id` values in the course to keep the Domain Layer small
    and avoid tight coupling to a Student object implementation.
    """

    course_id: str
    title: str
    start_date: date
    max_capacity: int
    _enrolled_student_ids: Set[str] = field(default_factory=set, repr=False)

    def __post_init__(self) -> None:
        """
        Validate invariants right after initialization ("fail fast").

        Invariants:
        - max_capacity must be a positive integer.
        - The current enrollment must not exceed max_capacity (safety check).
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
            # This should not happen in normal usage, but we guard the invariant.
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
    # Read-only derived information
    # -----------------------------

    @property
    def enrolled_count(self) -> int:
        """
        Returns the number of currently enrolled students.

        Kept as a property for readability and to avoid repeated len(...) calls
        spread across the codebase.
        """
        return len(self._enrolled_student_ids)

    @property
    def free_seats(self) -> int:
        """
        Returns how many free seats are still available in this course.

        This is a derived value:
            free_seats = max_capacity - enrolled_count

        Guarantee:
        This value is never negative if invariants are respected.
        """
        return self.max_capacity - self.enrolled_count

    def is_full(self) -> bool:
        """
        Returns True if the course has no free seats left.
        """
        return self.enrolled_count >= self.max_capacity

    def enrolled_student_ids(self) -> FrozenSet[str]:
        """
        Returns an immutable snapshot of enrolled student IDs.

        Why not return the internal set directly?
        - To protect invariants by preventing outside code from mutating it.
        - To make the Course responsible for keeping itself consistent.
        """
        return frozenset(self._enrolled_student_ids)

    # -----------------------------
    # Domain actions (write methods)
    # -----------------------------

    def add_student(self, student_id: str) -> None:
        """
        Enroll a student into the course.

        Parameters
        ----------
        student_id:
            The ID of the student to enroll.

        Raises
        ------
        AlreadyEnrolledError:
            If the student is already enrolled in this course.
        CourseFullError:
            If the course has no free seats left.

        Postcondition (if successful)
        -----------------------------
        - student_id is contained in `_enrolled_student_ids`
        - enrolled_count increased by 1
        - free_seats decreased by 1

        Notes
        -----
        This method does not know anything about:
        - Student objects
        - Repositories
        - UI messages or logging
        Those responsibilities belong to higher layers (Service/UI).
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
        Withdraw a student from the course.

        Parameters
        ----------
        student_id:
            The ID of the student to withdraw.

        Raises
        ------
        NotEnrolledError:
            If the student is not enrolled in this course.

        Postcondition (if successful)
        -----------------------------
        - student_id is NOT contained in `_enrolled_student_ids`
        - enrolled_count decreased by 1
        - free_seats increased by 1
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
