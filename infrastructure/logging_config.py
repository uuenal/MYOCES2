"""
Modul: logging_config.py

Aufgabe:
Zentrale Konfiguration fuer das Logging der OCES-Anwendung.

Warum zentral?
- Einheitliches Log-Format im ganzen Programm.
- Log-Level (DEBUG/INFO) kann an einer Stelle umgestellt werden.
- Vermeidet, dass logging.basicConfig(...) an mehreren Stellen aufgerufen wird.

Wichtig:
- Diese Funktion soll am Programmstart genau einmal aufgerufen werden (z. B. im CLI-Entrypoint).
"""

from __future__ import annotations

import logging
from typing import Optional


def configure_logging(level: int = logging.INFO, log_file: Optional[str] = None) -> None:
    """
    Konfiguriert das Logging.

    Parameter
    ---------
    level:
        Log-Level, z. B. logging.INFO oder logging.DEBUG.
    log_file:
        Optionaler Dateipfad. Wenn gesetzt, werden Logs zusaetzlich in diese Datei geschrieben.

    Hinweis
    -------
    - Wenn `log_file` None ist, wird nur auf die Konsole geloggt (StreamHandler).
    - Das Format enthaelt Zeit, Level, Logger-Name und Nachricht.
    """
    handlers = [logging.StreamHandler()]

    if log_file is not None:
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))

    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=handlers,
    )