"""
Module: course_repository.py

Responsibility:
Defines the abstract interface (port) for accessing and storing Course entities.

Why a repository interface?
- The Application/Service Layer must not depend on concrete storage details (DIP).
- We can start with an in-memory implementation and later replace it with a file/DB
  implementation without changing the service logic.

This is a PORT definition:
- Only method signatures and contracts.
- No implementation details.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable, Optional

from MYOCES.domain.course import Course


class CourseRepository(ABC):
    """
    Port (Interface): CourseRepository

    Provides access to Course entities for the Application/Service Layer.
    """

    @abstractmethod
    def get_by_id(self, course_id: str) -> Optional[Course]:
        """
        Retrieve a course by its ID.

        Returns
        -------
        Course | None
            The Course if found, otherwise None.
        """
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> Iterable[Course]:
        """
        Return all courses currently known by the system.

        Returns
        -------
        Iterable[Course]
            Iterable of all courses (order is not guaranteed).
        """
        raise NotImplementedError

    @abstractmethod
    def save(self, course: Course) -> None:
        """
        Persist a course entity.

        Contract
        --------
        - If the course already exists, it should be updated/overwritten.
        - If it does not exist, it should be created.

        Notes
        -----
        For in-memory repositories this usually means writing to a dict.
        For database repositories this would mean an upsert.
        """
        raise NotImplementedError

    @abstractmethod
    def delete_by_id(self, course_id: str) -> None:
        """Delete a course by its ID.

        Contract
        --------
        - If the course does not exist, the implementation may ignore the request
          or raise an exception (implementation choice). For the in-memory
          repository we choose to ignore silently.
        """
        raise NotImplementedError
