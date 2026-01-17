"""
Module: errors.py

Responsibility:
Defines domain-specific exceptions for the OCES Domain Layer.

Why domain-specific exceptions?
- They make error cases explicit and readable.
- They support "fail fast" behavior with clear intent.
- They avoid vague exceptions like ValueError sprinkled across the codebase.

Important:
This module must not contain any I/O logic.
"""


class OCESError(Exception):
    """
    Base class for all domain-specific exceptions in OCES.

    Having a common base exception makes it easier to catch
    "any OCES domain error" in higher layers (Service/UI),
    while still allowing precise handling of specific cases.
    """


class CourseFullError(OCESError):
    """
    Raised when trying to enroll a student into a course that has no free seats.
    """


class AlreadyEnrolledError(OCESError):
    """
    Raised when trying to enroll a student who is already enrolled in the course.
    """


class NotEnrolledError(OCESError):
    """
    Raised when trying to withdraw a student who is not enrolled in the course.
    """


class InvalidCapacityError(OCESError):
    """
    Raised when a course is created with an invalid capacity (e.g., <= 0).
    """


class InvalidCourseDataError(OCESError):
    """Raised when a course field other than capacity is invalid.

    Example cases:
    - empty course title
    - missing/invalid start date
    """
