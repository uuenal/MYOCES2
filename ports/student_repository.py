"""ports/student_repository.py

Aufgabe dieser Datei
-------------------
Diese Datei definiert die abstrakte Schnittstelle (Port) für das Lesen und Speichern
von Student-Objekten.

Warum ein Port?
---------------
Der Service hängt nur von dieser Schnittstelle ab (DIP) und nicht von einer konkreten
Speicherart (In-Memory, Datei, Datenbank, ...).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable, Optional

from MYOCES.domain.student import Student


class StudentRepository(ABC):
    """
    Port (Schnittstelle): StudentRepository
    """

    @abstractmethod
    def get_by_id(self, student_id: str) -> Optional[Student]:
        """
        Einen Student über seine ID laden.

        Returns
        -------
        Student | None
            Student-Objekt, falls vorhanden, sonst None.
        """
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> Iterable[Student]:
        """
        Alle aktuell bekannten Studierenden zurückgeben.
        """
        raise NotImplementedError

    @abstractmethod
    def save(self, student: Student) -> None:
        """
        Einen Student speichern.

        Vertrag:
        - Wenn der Student existiert, wird er überschrieben/aktualisiert.
        - Wenn er noch nicht existiert, wird er neu angelegt.
        """
        raise NotImplementedError
