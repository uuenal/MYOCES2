"""
Module: enrollment_service.py

Responsibility:
Implements the core use-cases (UC-01..UC-04) of the OCES system.

This module belongs to the Application/Service Layer:
- It orchestrates domain objects (Course, Student, Notification).
- It performs existence checks (course/student found?).
- It coordinates updates to repositories.
- It triggers notification dispatching.

Important boundaries:
- No CLI input()/print() here (UI layer responsibility).
- No concrete storage details here (Infrastructure responsibility).
- The service depends only on PORTS (interfaces) -> DIP.

Traceability:
- UC-01: list_courses()
- UC-02: enroll(student_id, course_id)
- UC-03: withdraw(student_id, course_id)
- UC-04: publish_course_update(course_id, message)
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import date
from typing import List, Optional

from MYOCES.domain.course import Course
from MYOCES.domain.enrollment import Enrollment
from MYOCES.domain.notification import Notification
from MYOCES.domain.student import Student
from MYOCES.ports.course_repository import CourseRepository
from MYOCES.ports.notification_dispatcher import NotificationDispatcher
from MYOCES.ports.student_repository import StudentRepository


# -----------------------------
# Application-layer exceptions
# -----------------------------

class CourseNotFoundError(Exception):
    """
    Raised by the service layer when a course_id does not exist in the repository.
    """


class StudentNotFoundError(Exception):
    """
    Raised by the service layer when a student_id does not exist in the repository.
    """


class CourseAlreadyExistsError(Exception):
    """Raised when trying to create a course with an ID that already exists."""


# -----------------------------
# DTOs (simple read models)
# -----------------------------

@dataclass(frozen=True, slots=True)
class CourseSummary:
    """
    Read-only Data Transfer Object (DTO) for course listing.

    Why a DTO?
    - The UI should not need direct access to the full domain object.
    - We can control exactly what is presented (UX).
    - Keeps the UI simple and avoids accidental domain mutations.
    """
    course_id: str
    title: str
    start_date: date
    max_capacity: int
    enrolled_count: int
    free_seats: int


# -----------------------------
# EnrollmentService
# -----------------------------

class EnrollmentService:
    """
    Application Service: EnrollmentService

    This is the "use-case orchestrator".
    It coordinates:
    - repositories (CourseRepository, StudentRepository)
    - domain entities (Course, Student)
    - notification dispatching (NotificationDispatcher)

    The service is designed for Dependency Injection:
    - We pass the dependencies in the constructor.
    """

    def __init__(
        self,
        course_repository: CourseRepository,
        student_repository: StudentRepository,
        notification_dispatcher: NotificationDispatcher,
        logger: Optional[logging.Logger] = None,
    ) -> None:
        self._course_repo = course_repository
        self._student_repo = student_repository
        self._notification_dispatcher = notification_dispatcher
        self._logger = logger if logger is not None else logging.getLogger(self.__class__.__name__)

    # -----------------------------
    # UC-01: Browse / list courses
    # -----------------------------

    def list_courses(self) -> List[CourseSummary]:
        """
        UC-01: Browse Courses

        Returns a list of CourseSummary DTOs for all available courses.

        Behavior:
        - If no courses exist, returns an empty list (no exception).
        - Logs an INFO message if the catalog is empty.

        Returns
        -------
        List[CourseSummary]
            A list of read-only course summaries.
        """
        courses = list(self._course_repo.list_all())

        if not courses:
            self._logger.info("Course catalog is empty.")
            return []

        summaries: List[CourseSummary] = []
        for course in courses:
            summaries.append(
                CourseSummary(
                    course_id=course.course_id,
                    title=course.title,
                    start_date=course.start_date,
                    max_capacity=course.max_capacity,
                    enrolled_count=course.enrolled_count,
                    free_seats=course.free_seats,
                )
            )

        self._logger.debug("Listed %d courses.", len(summaries))
        return summaries

    # -----------------------------
    # UC-02: Enroll in a course
    # -----------------------------

    def enroll(self, student_id: str, course_id: str) -> Enrollment:
        """
        UC-02: Enroll in Course

        Orchestrates:
        - load Student + Course
        - enforce domain rules (capacity, already enrolled, ...)
        - update both sides (Course + Student)
        - persist via repositories
        - log outcome

        Parameters
        ----------
        student_id:
            ID of the student enrolling.
        course_id:
            ID of the target course.

        Returns
        -------
        Enrollment
            A newly created Enrollment relation object (immutable).
            (We do not persist Enrollment separately in Must-Have scope.)

        Raises
        ------
        StudentNotFoundError:
            If the student does not exist.
        CourseNotFoundError:
            If the course does not exist.
        Domain exceptions:
            Propagated from Course/Student methods, e.g. CourseFullError, AlreadyEnrolledError.
        """
        student = self._require_student(student_id)
        course = self._require_course(course_id)

        # 1) Apply domain rules first (fail fast).
        course.add_student(student_id)
        student.add_course(course_id)

        # 2) Persist updates
        self._course_repo.save(course)
        self._student_repo.save(student)

        enrollment = Enrollment.create(student_id=student_id, course_id=course_id)

        self._logger.info("Enrollment successful: student=%s course=%s", student_id, course_id)
        self._logger.debug("Enrollment created at %s", enrollment.created_at_utc.isoformat())

        return enrollment

    # -----------------------------
    # UC-03: Withdraw from a course
    # -----------------------------

    def withdraw(self, student_id: str, course_id: str) -> None:
        """
        UC-03: Withdraw / Cancel Enrollment

        Orchestrates:
        - load Student + Course
        - enforce domain rules (must be enrolled)
        - update both sides (Course + Student)
        - persist via repositories
        - log outcome

        Raises
        ------
        StudentNotFoundError:
            If the student does not exist.
        CourseNotFoundError:
            If the course does not exist.
        Domain exceptions:
            Propagated from Course/Student methods, e.g. NotEnrolledError.
        """
        student = self._require_student(student_id)
        course = self._require_course(course_id)

        # 1) Apply domain rules first (fail fast).
        course.remove_student(student_id)
        student.remove_course(course_id)

        # 2) Persist updates
        self._course_repo.save(course)
        self._student_repo.save(student)

        self._logger.info("Withdrawal successful: student=%s course=%s", student_id, course_id)

    # -----------------------------
    # UC-04: Notify course updates
    # -----------------------------

    def publish_course_update(self, course_id: str, message: str) -> None:
        """
        UC-04: Notify Students about Course Updates

        Behavior:
        - Loads the course
        - Collects all enrolled students as recipients
        - Creates a Notification data object
        - Dispatches via NotificationDispatcher (infrastructure detail)

        Raises
        ------
        CourseNotFoundError:
            If the course does not exist.
        """
        course = self._require_course(course_id)
        recipients = course.enrolled_student_ids()

        if not recipients:
            self._logger.info(
                "No recipients for course update (course=%s). Notification not dispatched.",
                course_id,
            )
            return

        notification = Notification.create(
            message=message,
            recipient_student_ids=recipients,
            course_id=course_id,
        )

        self._notification_dispatcher.dispatch(notification)

        self._logger.info(
            "Published course update (course=%s) to %d recipients.",
            course_id,
            len(recipients),
        )

    # -----------------------------
    # Student convenience read model
    # -----------------------------

    def list_student_enrollments(self, student_id: str) -> List[CourseSummary]:
        """List all courses a given student is currently enrolled in.

        This supports the Student menu requirement: "view my enrollments".

        Returns
        -------
        List[CourseSummary]
            Summaries of the courses the student is enrolled in.
        """
        student = self._require_student(student_id)
        summaries: List[CourseSummary] = []

        for course_id in sorted(student.enrolled_course_ids()):
            course = self._course_repo.get_by_id(course_id)
            if course is None:
                # Defensive: a course might have been deleted.
                self._logger.warning(
                    "Student references missing course (student=%s course=%s).", 
                    student_id, 
                    course_id,
                )
                continue

            summaries.append(
                CourseSummary(
                    course_id=course.course_id,
                    title=course.title,
                    start_date=course.start_date,
                    max_capacity=course.max_capacity,
                    enrolled_count=course.enrolled_count,
                    free_seats=course.free_seats,
                )
            )

        return summaries

    # -----------------------------
    # Admin use-cases: manage courses
    # -----------------------------

    def create_course(self, course_id: str, title: str, start_date: date, max_capacity: int) -> Course:
        """Create a new course (Admin-only in UI).

        Raises
        ------
        CourseAlreadyExistsError:
            If a course with the same ID already exists.
        """
        if self._course_repo.get_by_id(course_id) is not None:
            raise CourseAlreadyExistsError(f"Course '{course_id}' already exists.")

        course = Course(course_id=course_id, title=title, start_date=start_date, max_capacity=max_capacity)
        self._course_repo.save(course)
        self._logger.info("Created course: %s", course_id)
        return course

    def update_course(self, course_id: str, new_title: Optional[str], new_start_date: Optional[date]) -> None:
        """Update course fields (Admin-only in UI).

        Notification rule:
        - If the course has enrolled students, they are notified about the change.
        """
        course = self._require_course(course_id)
        before_title = course.title
        before_start = course.start_date

        changes: List[str] = []
        if new_title is not None and new_title.strip() and new_title.strip() != course.title:
            course.update_title(new_title)
            changes.append(f"title: '{before_title}' -> '{course.title}'")

        if new_start_date is not None and new_start_date != course.start_date:
            course.update_start_date(new_start_date)
            changes.append(f"start_date: {before_start.isoformat()} -> {course.start_date.isoformat()}")

        if not changes:
            self._logger.info("No changes applied to course %s.", course_id)
            return

        self._course_repo.save(course)
        self._logger.info("Updated course %s (%s)", course_id, "; ".join(changes))

        recipients = course.enrolled_student_ids()
        if recipients:
            msg = f"Course '{course_id}' updated: " + "; ".join(changes)
            notification = Notification.create(message=msg, recipient_student_ids=recipients, course_id=course_id)
            self._notification_dispatcher.dispatch(notification)

    def delete_course(self, course_id: str) -> None:
        """Delete a course (Admin-only in UI).

        Notification rule:
        - All currently enrolled students are notified.

        Consistency rule:
        - Each enrolled student is updated to remove this course from their enrollments.
        """
        course = self._require_course(course_id)
        recipients = course.enrolled_student_ids()
        course_title = course.title

        # 1) Clean student state (remove the course enrollment from each student)
        for student_id in recipients:
            student = self._student_repo.get_by_id(student_id)
            if student is None:
                self._logger.warning(
                    "Enrolled student not found during course deletion (student=%s course=%s).",
                    student_id,
                    course_id,
                )
                continue

            # Defensive: student might already be cleaned.
            if student.is_enrolled_in(course_id):
                student.remove_course(course_id)
                self._student_repo.save(student)

        # 2) Delete course from repository
        self._course_repo.delete_by_id(course_id)
        self._logger.info("Deleted course: %s", course_id)

        # 3) Notify enrolled students (if any)
        if recipients:
            msg = f"Course '{course_id}' ('{course_title}') was deleted."
            notification = Notification.create(message=msg, recipient_student_ids=recipients, course_id=course_id)
            self._notification_dispatcher.dispatch(notification)

    # -----------------------------
    # Internal helper methods
    # -----------------------------

    def _require_course(self, course_id: str) -> Course:
        """
        Helper: Retrieve a course or raise a clear application exception.

        We keep this logic centralized to avoid repeating it in every use-case method.
        """
        course = self._course_repo.get_by_id(course_id)
        if course is None:
            self._logger.error("Course not found: course_id=%s", course_id)
            raise CourseNotFoundError(f"Course '{course_id}' was not found.")
        return course

    def _require_student(self, student_id: str) -> Student:
        """
        Helper: Retrieve a student or raise a clear application exception.
        """
        student = self._student_repo.get_by_id(student_id)
        if student is None:
            self._logger.error("Student not found: student_id=%s", student_id)
            raise StudentNotFoundError(f"Student '{student_id}' was not found.")
        return student
