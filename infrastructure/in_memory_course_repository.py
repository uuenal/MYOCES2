"""
Module: in_memory_course_repository.py

Responsibility:
In-memory implementation of the CourseRepository port.

Why in-memory?
- The requirements do not demand a database.
- It keeps the system simple and focused on core functionality (Must-Have).
- It is easy to test and easy to replace later (Trade-off).

This is Infrastructure:
- It contains storage details (a dict).
"""

from __future__ import annotations

from typing import Dict, Iterable, Optional

from MYOCES.domain.course import Course
from MYOCES.ports.course_repository import CourseRepository


class InMemoryCourseRepository(CourseRepository):
    """
    Stores Course objects in memory.

    Implementation detail:
    - Courses are stored by their course_id in a dictionary.
    """

    def __init__(self) -> None:
        self._courses_by_id: Dict[str, Course] = {}

    def get_by_id(self, course_id: str) -> Optional[Course]:
        """
        Return a Course by its ID, or None if not found.
        """
        return self._courses_by_id.get(course_id)

    def list_all(self) -> Iterable[Course]:
        """
        Return an iterable of all courses.
        """
        return list(self._courses_by_id.values())

    def save(self, course: Course) -> None:
        """
        Insert or update a course in the repository.
        """
        self._courses_by_id[course.course_id] = course

    def delete_by_id(self, course_id: str) -> None:
        """Delete a course by its ID.

        If the course does not exist, do nothing.
        """
        self._courses_by_id.pop(course_id, None)
