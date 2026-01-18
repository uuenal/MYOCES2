"""ports/course_repository.py

Aufgabe dieser Datei
-------------------
Diese Datei definiert die abstrakte Schnittstelle (Port) für das Lesen und Speichern
von Course-Objekten.

Warum ein Repository als Port?
------------------------------
- Die Anwendungsschicht (Service) soll nicht von konkreten Speicher-Details abhängen (DIP).
- Wir können mit einer In-Memory-Implementierung starten und später z. B. Datei/DB
  ergänzen, ohne die Service-Logik zu ändern.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable, Optional

from MYOCES.domain.course import Course


class CourseRepository(ABC):
    """
    Port (Schnittstelle): CourseRepository

    Ermöglicht dem Service Zugriff auf Course-Objekte.
    """

    @abstractmethod
    def get_by_id(self, course_id: str) -> Optional[Course]:
        """
        Einen Kurs über seine ID laden.

        Returns
        -------
        Course | None
            Course-Objekt, falls vorhanden, sonst None.
        """
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> Iterable[Course]:
        """
        Alle aktuell bekannten Kurse zurückgeben.

        Returns
        -------
        Iterable[Course]
            Iterable mit allen Kursen (Reihenfolge ist nicht garantiert).
        """
        raise NotImplementedError

    @abstractmethod
    def save(self, course: Course) -> None:
        """
        Einen Kurs speichern.

        Vertrag
        -------
        - Wenn der Kurs bereits existiert, wird er überschrieben/aktualisiert.
        - Wenn er noch nicht existiert, wird er neu angelegt.
        """
        raise NotImplementedError
    
    @abstractmethod
    def delete_by_id(self, course_id: str) -> None:
        """
        Delete a course by its ID.

        """
        raise NotImplementedError
