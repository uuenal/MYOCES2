"""
Modul: errors.py

Aufgabe:
Definiert fachliche Exceptions (Fehlerklassen) für die Domain-Schicht von OCES.

Warum eigene Exceptions?
- Fehlerfälle sind eindeutig benannt und dadurch leichter zu lesen.
- Höhere Schichten (Service/CLI) können gezielt darauf reagieren.
- Wir vermeiden unspezifische Standardfehler wie ValueError an vielen Stellen.
"""


class OCESError(Exception):
    """
    Basisklasse für alle fachlichen Exceptions in OCES.

    Vorteil einer gemeinsamen Basisklasse:
    - In höheren Schichten kann man bei Bedarf „alle OCES-Domain-Fehler“ abfangen.
    - Trotzdem bleiben spezifische Fehler (z. B. CourseFullError) separat behandelbar.
    """


class CourseFullError(OCESError):
    """Wird ausgelöst, wenn ein Kurs keine freien Plätze mehr hat."""


class AlreadyEnrolledError(OCESError):
    """Wird ausgelöst, wenn ein Student doppelt in denselben Kurs eingeschrieben werden soll."""


class NotEnrolledError(OCESError):
    """Wird ausgelöst, wenn ein Student aus einem Kurs entfernt werden soll, in dem er nicht eingeschrieben ist."""


class InvalidCapacityError(OCESError):
    """Wird ausgelöst, wenn ein Kurs mit einer ungültigen Kapazität erstellt wird (z. B. <= 0)."""

class InvalidCourseDataError(OCESError):
    """Raised when a course field other than capacity is invalid.

    Example cases:
    - empty course title
    - missing/invalid start date
    """