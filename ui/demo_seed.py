"""Module: demo_seed.py

Responsibility:
Provides helper functions to create demo/seed data for the CLI.

Why is this a separate module?
- Keeps `cli.py` focused on interaction and menu handling (Single Responsibility).
- Demo data is not core business logic; it is only for quick manual testing and the 3-minute pitch.

Notes:
- This module intentionally targets the in-memory repositories used in the CLI.
- In a production system, seeding would likely be done via migrations, fixtures, or admin tools.
"""

from __future__ import annotations

from datetime import date

from MYOCES.domain.course import Course
from MYOCES.domain.student import Student
from MYOCES.infrastructure.in_memory_course_repository import InMemoryCourseRepository
from MYOCES.infrastructure.in_memory_student_repository import InMemoryStudentRepository


def seed_demo_data(
    course_repo: InMemoryCourseRepository,
    student_repo: InMemoryStudentRepository,
) -> None:
    """Create a small demo dataset.

    This supports quick testing and the 3-minute pitch/demo.

    Parameters
    ----------
    course_repo:
        Repository used to store courses.
    student_repo:
        Repository used to store students.
    """

    course_repo.save(
        Course(
            course_id="C1",
            title="Software Engineering",
            start_date=date(2026, 2, 1),
            max_capacity=2,
        )
    )
    course_repo.save(
        Course(
            course_id="C2",
            title="System Theory",
            start_date=date(2026, 3, 1),
            max_capacity=1,
        )
    )
    course_repo.save(
        Course(
            course_id="C3",
            title="Mechatronics",
            start_date=date(2026, 4, 1),
            max_capacity=3,
        )
    )

    student_repo.save(Student(student_id="S1", name="Alice"))
    student_repo.save(Student(student_id="S2", name="Bob"))
    student_repo.save(Student(student_id="S3", name="Charlie"))

    print("Demo data added: 3 courses (C1-C3), 3 students (S1-S3).")
