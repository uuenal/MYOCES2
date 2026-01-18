# Online Course Enrollment System (OCES)

## 1. Überblick
Das Online Course Enrollment System (OCES) ist ein konsolenbasiertes Python-Programm zur Verwaltung von Kursen und Einschreibungen.
Studierende können verfügbare Kurse einsehen, sich selbst einschreiben und sich wieder austragen.
Lehrende (Admin) können Kurse anlegen, bearbeiten und löschen sowie eingeschriebene Studierende über Änderungen informieren.
Der Fokus des Projekts liegt auf:
korrekter fachlicher Logik (z. B. Kapazitätsgrenzen),
sauberer Softwarearchitektur,
nachvollziehbarem und wartbarem Code.

## 2. Zielsetzung und Umfang
Ziel des Projekts ist es, ein funktionsfähiges und gut strukturiertes Programm zu entwickeln, das zentrale Anforderungen eines Einschreibungssystems abdeckt.

Umfang (bewusst begrenzt):
- Verwaltung von Kursen mit begrenzter Teilnehmerzahl
- Ein- und Ausschreiben von Studierenden
- Rollenunterscheidung zwischen Student und Lehrendem (Admin)
- Benachrichtigungen bei Kursänderungen

Nicht Teil des Projekts sind:
- grafische Benutzeroberflächen
- persistente Datenbanken
- Benutzer-Authentifizierung
- komplexe Rollen- oder Rechtesysteme
Diese Einschränkungen sind bewusst gewählt, um den Fokus auf Kernlogik und Architektur zu legen.

## 3. Rollen und Funktionen
### 3.1 Student
Ein Student arbeitet immer nur für sich selbst.
Ein Student kann:
- verfügbare Kurse anzeigen
- sich selbst in einen Kurs einschreiben
- sich selbst aus einem Kurs wieder austragen
- seine eigenen Einschreibungen anzeigen

Ein Student kann nicht:
- andere Studierende verwalten
- Kurse anlegen, bearbeiten oder löschen

### 3.2 Lehrender (Admin)
Ein Lehrender verwaltet Kurse.
Ein Admin kann:
- Kurse anlegen (inklusive Kursname, Startdatum und Kapazität)
- Kurse bearbeiten (z. B. Name oder Startdatum ändern)
- Kurse löschen

## 4. Architekturübersicht
Das Projekt ist in mehrere Schichten unterteilt:
- Domain Layer
    Enthält die fachliche Logik (z. B. Course, Student, Enrollment) und prüft Regeln wie Kapazitätsgrenzen.
- Application Layer
    Enthält den zentralen Service (EnrollmentService), der die Anwendungsfälle steuert und Domain-Objekte verwendet.
- Ports
    Definieren Schnittstellen für Repositories und Benachrichtigungen, um Abhängigkeiten zu reduzieren.
- Infrastructure Layer
    Enthält konkrete Implementierungen, z. B. In-Memory-Speicherung und Konsolen-Benachrichtigungen.
- UI Layer (CLI)
    Verantwortlich für Benutzereingaben, Menüs und Ausgaben in der Konsole.
Diese Struktur erleichtert das Verständnis, die Erweiterbarkeit und die Testbarkeit des Codes.

## 5. Software-Engineering-Prinzipien
Im Projekt werden zentrale Konzepte aus der Vorlesung angewendet:
Objektorientierte Programmierung (OOP)
Fachliche Konzepte werden als Klassen modelliert.
SOLID-Prinzipien (ausgewählt)
klare Verantwortlichkeiten der Klassen
Trennung von Fachlogik und Benutzerschnittstelle
Nutzung von Schnittstellen (Ports) zur Entkopplung
Fehlerbehandlung
Fachliche Fehler (z. B. Kurs voll, Student nicht eingeschrieben) werden über eigene Exceptions behandelt.
Logging
Zur besseren Nachvollziehbarkeit von Programmabläufen.

## 6. Tests
Es existiert ein gezielter Unit-Test für die fachlich kritischste Klasse (Course).
Getestet wird unter anderem:
- Einhaltung der maximalen Kurskapazität
- korrektes Freigeben von Plätzen beim Ausschreiben
- Der Test nutzt das unittest-Framework und folgt dem Arrange-Act-Assert-Prinzip.

## 7. Ausführen des Programms
Voraussetzungen
- Python 3.10 oder neuer
- keine externen Bibliotheken notwendig

### Start des Programms
Im Projekt-Root-Verzeichnis:

- python3 -m MYOCES.ui.cli

Nutzung
Beim Start wird die Rolle ausgewählt (Student oder Admin)
Über Menüs können die jeweiligen Funktionen ausgeführt werden
Optional können Demo-Daten geladen werden, um das System schnell zu testen

## 8. Projektstruktur
![alt text](image.png)