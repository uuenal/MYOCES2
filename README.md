# Online Course Enrollment System (OCES)

## Overview

The Online Course Enrollment System (OCES) is a Python-based application that allows students to:
    - browse available courses,
    - enroll in courses with limited capacity,
    - withdraw from enrolled courses,
    - receive notifications about course-related updates.
The system focuses on robust core functionality and clean software architecture, rather than graphical user interfaces.

## Motivation & Scope
Educational institutions require reliable systems to manage course enrollments efficiently.
OCES provides a minimal but solid prototype that demonstrates:
    - correct handling of enrollment limits,
    - consistent state updates when enrolling or withdrawing,
    - clear separation of responsibilities following software engineering best practices.
Out of scope (by design):
    - graphical UI,
    - persistent database,
    - authentication,
    - waitlists or advanced role management.
These decisions are conscious trade-offs to keep the focus on core requirements.

## Architecture

OCES follows a layered architecture:
Domain Layer
- Core business logic and rules (Course, Student, Enrollment, Notification)

Application Layer
- Use-case orchestration via EnrollmentService

Infrastructure Layer
- In-memory repositories, console-based notification dispatcher, logging configuration

UI Layer (CLI)
- Simple command-line interface for interaction

This structure ensures:
- high cohesion,
- low coupling,
- easy testability and extensibility.

## Software Engineering Principles
The project explicitly applies concepts covered in the lecture:

Object-Oriented Programming (OOP)
- Clear modeling of domain concepts as classes with well-defined responsibilities.

SOLID Principles
- SRP: Each class has one clear responsibility.
- DIP: Application logic depends on interfaces (ports), not concrete implementations.
- OCP: The system can be extended (e.g., persistence, notification channels) without modifying   existing core logic.

Exception Handling
- Domain-specific exceptions
- “Fail fast” behavior with clear error semantics

Logging
- Centralized logging configuration
- Meaningful log levels (INFO, WARNING, ERROR, DEBUG)

## How to Run

Requirements
- Python 3.10+
- No external libraries required

Steps
1. Clone or download the project
2. Navigate to the project root directory
3. Run the CLI:
    - python3 -m MYOCES.ui.cli

Using the CLI
- Select option 5 to add demo data (courses and students)
- Use options:
    1 to list courses
    2 to enroll a student
    3 to withdraw a student
    4 to publish a course update (notification)
- Exit with 0

## Testing

The project includes one focused unit test, as required:
- Tested class: Course
- Reason:
    The course entity contains the most critical business rule:
    a course must never be overbooked, and withdrawing must free seats correctly.

The test uses:
- Python unittest
- AAA pattern (Arrange – Act – Assert)
This ensures confidence in the system’s core behavior.

## Project Structure

![alt text](image.png)

ocess/
├─ domain/          # Core business logic
├─ application/     # Use-case orchestration
├─ ports/           # Interfaces (DIP)
├─ infrastructure/  # In-memory implementations, logging
├─ ui/              # Command Line Interface
├─ tests/           # Unit tests
└─ README.md

## Notes

# 1. Schritt: konkrete Projektgerüst aufbauen

# 2. Schritt: Course implementieren

    - errors.py
    - course.py

# 3. Schritt: Student implementieren

    - student.py

# Schritt 4: Enrollment implementieren

    - enrollment.py

# Schritt 5: Notification implementieren

    - notification.py

# Schritt 6: Ports definieren

    - alle ports Dateien

# Schritt 7: Infrastructure implementieren

    - alle infrastructure Dateien

# Schritt 8: EnrollmentService implementieren

    - enrollment_service.py

# Schritt 9: Unit Test (Course) implementieren

    - test_cource.py

# Schritt 10: CLI implementieren

    - cli.py