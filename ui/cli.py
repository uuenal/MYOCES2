"""
Module: cli.py

Responsibility:
Command Line Interface (CLI) for the OCES application.

New requirement (role-based UI):
- At startup the user must choose a role:
    1) Student
    2) Lecturer (Admin)
- The chosen role applies for the whole session.
- Students may only act for themselves (no operations for other students).
- Admins manage courses (create/update/delete) including mandatory start date.
- When admins update/delete a course, enrolled students must be notified.

Important boundaries (architecture):
- CLI contains only interaction logic (input/print) and error handling.
- All business rules and orchestration live in EnrollmentService + Domain.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import date
from typing import Optional

from MYOCES.application.enrollment_service import (
    CourseAlreadyExistsError,
    CourseNotFoundError,
    EnrollmentService,
    StudentNotFoundError,
)
from MYOCES.domain.errors import OCESError
from MYOCES.domain.student import Student
from MYOCES.infrastructure.console_notification_dispatcher import ConsoleNotificationDispatcher
from MYOCES.infrastructure.in_memory_course_repository import InMemoryCourseRepository
from MYOCES.infrastructure.in_memory_student_repository import InMemoryStudentRepository
from MYOCES.infrastructure.logging_config import configure_logging


# -----------------------------------------------------------------------------
# CLI Utilities
# -----------------------------------------------------------------------------


def _prompt_non_empty(prompt: str) -> str:
    """Prompt the user until a non-empty string is entered."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input must not be empty. Please try again.")


def _prompt_int(prompt: str) -> int:
    """Prompt the user until a valid integer is entered."""
    while True:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            print("Please enter a valid integer.")


def _prompt_date_iso(prompt: str) -> date:
    """Prompt the user for a date in ISO format (YYYY-MM-DD)."""
    while True:
        raw = input(prompt).strip()
        try:
            return date.fromisoformat(raw)
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD (e.g. 2026-01-31).")


def _print_header(title: str) -> None:
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# -----------------------------------------------------------------------------
# Menus
# -----------------------------------------------------------------------------


def _print_student_menu(student_id: str) -> None:
    print()
    print(f"=== OCES (Student) | You are: {student_id} ===")
    print("1) List courses")
    print("2) Enroll in a course")
    print("3) Withdraw from a course")
    print("4) View my enrollments")
    print("5) Add demo data (courses + students)")
    print("0) Exit")
    print("--------------------------------------------")


def _print_admin_menu() -> None:
    print()
    print("=== OCES (Lecturer/Admin) ===")
    print("1) List courses")
    print("2) Create course")
    print("3) Update course (title / start date)")
    print("4) Delete course")
    print("0) Exit")
    print("--------------------------------------------")


# -----------------------------------------------------------------------------
# Student session
# -----------------------------------------------------------------------------


def _ensure_student_exists(service: EnrollmentService, student_repo: InMemoryStudentRepository) -> str:
    """Ask for a student ID and make sure it exists.

    This function enforces the requirement:
    - A student session is always "one student working for themselves".
    """
    _print_header("Student login")
    student_id = _prompt_non_empty("Enter your Student ID: ")

    # If the student is not in the repository yet, we create a minimal record.
    try:
        service.list_student_enrollments(student_id)
        return student_id
    except StudentNotFoundError:
        name = _prompt_non_empty("Student not found. Enter your name to create a new student: ")
        student_repo.save(Student(student_id=student_id, name=name))
        return student_id
    
def _seed_demo_data(course_repo: InMemoryCourseRepository, student_repo: InMemoryStudentRepository) -> None:
    """Create a small demo dataset.

    This supports quick testing and the 3-minute pitch/demo.
    """
    from MYOCES.domain.course import Course

    course_repo.save(Course(course_id="C1", title="Software Engineering", start_date=date(2026, 2, 1), max_capacity=2))
    course_repo.save(Course(course_id="C2", title="System Theory", start_date=date(2026, 3, 1), max_capacity=1))
    course_repo.save(Course(course_id="C3", title="Mechatronics", start_date=date(2026, 4, 1), max_capacity=3))

    student_repo.save(Student(student_id="S1", name="Alice"))
    student_repo.save(Student(student_id="S2", name="Bob"))
    student_repo.save(Student(student_id="S3", name="Charlie"))

    print("Demo data added: 3 courses (C1-C3), 3 students (S1-S3).")


def _run_student_session(
    service: EnrollmentService,
    student_id: str,
    course_repo: InMemoryCourseRepository,
    student_repo: InMemoryStudentRepository,
    logger: logging.Logger,
) -> None:
    """Run the interactive student menu.

    Security/authorization policy:
    - Student is never asked for other student IDs.
    - All actions are executed for `student_id` only.
    """
    while True:
        _print_student_menu(student_id)
        choice = input("Select an option: ").strip()

        try:
            if choice == "1":
                summaries = service.list_courses()
                if not summaries:
                    print("No courses available.")
                else:
                    print("\nAvailable courses:")
                    for s in summaries:
                        print(
                            f"- {s.course_id} | {s.title} | start={s.start_date.isoformat()} | "
                            f"capacity={s.max_capacity} | enrolled={s.enrolled_count} | free={s.free_seats}"
                        )

            elif choice == "2":
                course_id = _prompt_non_empty("Course ID: ")
                enrollment = service.enroll(student_id=student_id, course_id=course_id)
                print(f"Enrollment successful! (created_at_utc={enrollment.created_at_utc.isoformat()})")

            elif choice == "3":
                course_id = _prompt_non_empty("Course ID: ")
                service.withdraw(student_id=student_id, course_id=course_id)
                print("Withdrawal successful!")

            elif choice == "4":
                my_courses = service.list_student_enrollments(student_id)
                if not my_courses:
                    print("You are currently not enrolled in any course.")
                else:
                    print("\nYour enrollments:")
                    for s in my_courses:
                        print(f"- {s.course_id} | {s.title} | start={s.start_date.isoformat()}")

            elif choice == "5":
                _seed_demo_data(course_repo, student_repo)


            elif choice == "0":
                logger.info("Exiting OCES CLI (student session).")
                print("Bye!")
                break

            else:
                print("Unknown option. Please select a valid menu entry.")

        except (CourseNotFoundError,) as e:
            logger.warning("Student action failed (not found): %s", e)
            print(f"Error: {e}")

        except OCESError as e:
            logger.warning("Student action failed (domain rule): %s", e)
            print(f"Domain error: {e}")

        except Exception as e:
            logger.exception("Unexpected error in student session: %s", e)
            print("Unexpected error. Please check logs for details.")


# -----------------------------------------------------------------------------
# Admin session
# -----------------------------------------------------------------------------


def _run_admin_session(
    service: EnrollmentService,
    #course_repo: InMemoryCourseRepository,
    #student_repo: InMemoryStudentRepository,
    logger: logging.Logger,
) -> None:
    """Run the interactive admin menu."""
    while True:
        _print_admin_menu()
        choice = input("Select an option: ").strip()

        try:
            if choice == "1":
                summaries = service.list_courses()
                if not summaries:
                    print("No courses available.")
                else:
                    print("\nCourses:")
                    for s in summaries:
                        print(
                            f"- {s.course_id} | {s.title} | start={s.start_date.isoformat()} | "
                            f"capacity={s.max_capacity} | enrolled={s.enrolled_count} | free={s.free_seats}"
                        )

            elif choice == "2":
                course_id = _prompt_non_empty("New course ID: ")
                title = _prompt_non_empty("Course title: ")
                start = _prompt_date_iso("Start date (YYYY-MM-DD): ")
                capacity = _prompt_int("Max capacity (integer > 0): ")
                service.create_course(course_id=course_id, title=title, start_date=start, max_capacity=capacity)
                print("Course created.")

            elif choice == "3":
                course_id = _prompt_non_empty("Course ID to update: ")
                print("Leave input empty to keep the current value.")

                new_title_raw = input("New title: ").strip()
                new_title = new_title_raw if new_title_raw else None

                new_date_raw = input("New start date (YYYY-MM-DD): ").strip()
                new_start_date = date.fromisoformat(new_date_raw) if new_date_raw else None

                service.update_course(course_id=course_id, new_title=new_title, new_start_date=new_start_date)
                print("Course update processed (notification sent if students were enrolled).")

            elif choice == "4":
                course_id = _prompt_non_empty("Course ID to delete: ")
                confirm = input(f"Really delete course '{course_id}'? (y/N): ").strip().lower()
                if confirm == "y":
                    service.delete_course(course_id)
                    print("Course deleted (notification sent if students were enrolled).")
                else:
                    print("Deletion cancelled.")

            #elif choice == "5":
                #_seed_demo_data(course_repo, student_repo)

            elif choice == "0":
                logger.info("Exiting OCES CLI (admin session).")
                print("Bye!")
                break

            else:
                print("Unknown option. Please select a valid menu entry.")

        except (CourseNotFoundError, StudentNotFoundError) as e:
            logger.warning("Admin action failed (not found): %s", e)
            print(f"Error: {e}")

        except CourseAlreadyExistsError as e:
            logger.warning("Admin action failed (already exists): %s", e)
            print(f"Error: {e}")

        except OCESError as e:
            logger.warning("Admin action failed (domain rule): %s", e)
            print(f"Domain error: {e}")

        except ValueError as e:
            # ValueError can happen for date parsing in the admin update flow.
            logger.warning("Admin input error: %s", e)
            print(f"Input error: {e}")

        except Exception as e:
            logger.exception("Unexpected error in admin session: %s", e)
            print("Unexpected error. Please check logs for details.")


# -----------------------------------------------------------------------------
# Main entrypoint
# -----------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class _WiredApp:
    """Simple container for the wired dependencies."""

    service: EnrollmentService
    course_repo: InMemoryCourseRepository
    student_repo: InMemoryStudentRepository


def _wire_app() -> _WiredApp:
    """Create and wire all dependencies.

    This keeps `run_cli()` short and makes wiring explicit and testable.
    """
    course_repo = InMemoryCourseRepository()
    student_repo = InMemoryStudentRepository()
    dispatcher = ConsoleNotificationDispatcher()

    service = EnrollmentService(
        course_repository=course_repo,
        student_repository=student_repo,
        notification_dispatcher=dispatcher,
    )

    return _WiredApp(service=service, course_repo=course_repo, student_repo=student_repo)


def run_cli(log_level: int = logging.INFO) -> None:
    """Start the interactive CLI application."""
    configure_logging(level=log_level)
    logger = logging.getLogger("OCES-CLI")
    logger.info("Starting OCES CLI (role-based)...")

    app = _wire_app()

    # 1) Role selection (must happen before any menu)
    _print_header("OCES - Role selection")
    print("Please select your role:")
    print("1) Student")
    print("2) Lecturer (Admin)")

    while True:
        role = input("Your choice (1/2): ").strip()
        if role in {"1", "2"}:
            break
        print("Invalid choice. Please enter 1 or 2.")

    # 2) Start the correct session
    if role == "1":
        student_id = _ensure_student_exists(app.service, app.student_repo)
        _run_student_session(app.service, student_id, app.course_repo, app.student_repo, logger)
    else:
        _run_admin_session(app.service, logger)


if __name__ == "__main__":
    run_cli(log_level=logging.INFO)
