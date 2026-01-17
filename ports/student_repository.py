"""
Module: student_repository.py

Responsibility:
Defines the abstract interface (port) for accessing and storing Student entities.

This port supports Dependency Inversion:
The Application/Service Layer depends on this abstraction rather than concrete storage.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable, Optional

from MYOCES.domain.student import Student


class StudentRepository(ABC):
    """
    Port (Interface): StudentRepository
    """

    @abstractmethod
    def get_by_id(self, student_id: str) -> Optional[Student]:
        """
        Retrieve a student by its ID.

        Returns
        -------
        Student | None
            The Student if found, otherwise None.
        """
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> Iterable[Student]:
        """
        Return all students currently known by the system.
        """
        raise NotImplementedError

    @abstractmethod
    def save(self, student: Student) -> None:
        """
        Persist a student entity.

        Contract:
        - Update if exists, insert if not.
        """
        raise NotImplementedError
