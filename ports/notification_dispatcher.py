"""ports/notification_dispatcher.py

Aufgabe dieser Datei
-------------------
Diese Datei definiert die abstrakte Schnittstelle (Port) für Benachrichtigungen.

Warum ein Port?
---------------
So können wir zunächst eine einfache Ausgabe über die Konsole nutzen und später
z. B. auf E-Mail oder eine Datei umstellen, ohne die Service-Logik zu ändern (DIP).
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from MYOCES.domain.notification import Notification


class NotificationDispatcher(ABC):
    """
    Port (Schnittstelle): NotificationDispatcher
    """

    @abstractmethod
    def dispatch(self, notification: Notification) -> None:
        """
        Liefert genau eine Benachrichtigung aus.

        Hinweise:
        - Der konkrete Weg ist implementationsabhängig (Konsole, E-Mail, ...).
        - Implementierungen sollten mit "keine Empfänger" sinnvoll umgehen.
          Im Idealfall sorgt aber schon der Service dafür, dass keine leeren
          Benachrichtigungen verschickt werden.
        """
        raise NotImplementedError
