"""
Module: test_course.py

Responsibility:
Unit tests for the Domain Entity `Course`.

Why test Course?
- Course contains the critical business rule: no overbooking.
- If this fails, the whole system is functionally incorrect.

Test style:
- unittest framework
- AAA pattern (Arrange -> Act -> Assert)
"""

import unittest
from datetime import date

from MYOCES.domain.course import Course
from MYOCES.domain.errors import (
    AlreadyEnrolledError,
    CourseFullError,
    NotEnrolledError,
    InvalidCapacityError,
)


class TestCourse(unittest.TestCase):
    """
    Unit tests for Course.

    We focus on a small set of high-value tests that protect the most important
    invariants (capacity, membership, seat availability).
    """

    def test_enroll_within_capacity_succeeds(self) -> None:
        # Arrange
        course = Course(course_id="C1", title="Software Engineering", start_date=date(2026, 1, 1), max_capacity=2)

        # Act
        course.add_student("S1")

        # Assert
        self.assertEqual(course.enrolled_count, 1)
        self.assertEqual(course.free_seats, 1)
        self.assertIn("S1", course.enrolled_student_ids())

    def test_enroll_denied_when_course_is_full(self) -> None:
        # Arrange
        course = Course(course_id="C1", title="Software Engineering", start_date=date(2026, 1, 1), max_capacity=1)
        course.add_student("S1")  # course is now full

        # Act + Assert
        with self.assertRaises(CourseFullError):
            course.add_student("S2")

        # Assert (state must remain consistent)
        self.assertEqual(course.enrolled_count, 1)
        self.assertEqual(course.free_seats, 0)
        self.assertIn("S1", course.enrolled_student_ids())
        self.assertNotIn("S2", course.enrolled_student_ids())

    def test_enroll_denied_when_student_already_enrolled(self) -> None:
        # Arrange
        course = Course(course_id="C1", title="Software Engineering", start_date=date(2026, 1, 1), max_capacity=2)
        course.add_student("S1")

        # Act + Assert
        with self.assertRaises(AlreadyEnrolledError):
            course.add_student("S1")

        # Assert (no duplicates, state unchanged)
        self.assertEqual(course.enrolled_count, 1)
        self.assertEqual(course.free_seats, 1)

    def test_withdraw_frees_a_seat(self) -> None:
        # Arrange
        course = Course(course_id="C1", title="Software Engineering", start_date=date(2026, 1, 1), max_capacity=1)
        course.add_student("S1")

        # Act
        course.remove_student("S1")

        # Assert
        self.assertEqual(course.enrolled_count, 0)
        self.assertEqual(course.free_seats, 1)
        self.assertNotIn("S1", course.enrolled_student_ids())

    def test_withdraw_denied_when_student_not_enrolled(self) -> None:
        # Arrange
        course = Course(course_id="C1", title="Software Engineering", start_date=date(2026, 1, 1), max_capacity=1)

        # Act + Assert
        with self.assertRaises(NotEnrolledError):
            course.remove_student("S1")

        # Assert (state unchanged)
        self.assertEqual(course.enrolled_count, 0)
        self.assertEqual(course.free_seats, 1)

    def test_invalid_capacity_rejected(self) -> None:
        # Arrange + Act + Assert
        with self.assertRaises(InvalidCapacityError):
            Course(course_id="C1", title="Software Engineering", start_date=date(2026, 1, 1), max_capacity=0)

        with self.assertRaises(InvalidCapacityError):
            Course(course_id="C1", title="Software Engineering", start_date=date(2026, 1, 1), max_capacity=-5)


if __name__ == "__main__":
    unittest.main()
