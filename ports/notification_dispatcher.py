"""
Module: notification_dispatcher.py

Responsibility:
Defines the abstract interface (port) for dispatching notifications.

Important:
A dispatcher does NOT decide which students to notify.
That decision belongs to the Application/Service Layer (Use-Case orchestration).

This port allows us to start with a console output dispatcher and later switch to
e-mail / push / file logging etc. without changing service logic (DIP).
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from MYOCES.domain.notification import Notification


class NotificationDispatcher(ABC):
    """
    Port (Interface): NotificationDispatcher
    """

    @abstractmethod
    def dispatch(self, notification: Notification) -> None:
        """
        Deliver a single notification.

        Notes:
        - Delivery mechanism is implementation-specific (console, email, etc.).
        - Implementations should handle "no recipients" gracefully, but ideally
          the service layer avoids dispatching empty notifications.
        """
        raise NotImplementedError
