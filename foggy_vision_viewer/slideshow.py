"""Auto-advance timer for the viewer.

The timer runs on the Tk event loop via ``after``.  This class owns only the
timer mechanics: starting, cancelling, and firing the callback.  The owner
decides *whether* advancing is possible (e.g. that there is a next image) and
calls :meth:`Slideshow.restart` whenever the image on screen changes.
"""

from __future__ import annotations

import tkinter as tk
from typing import Callable, Optional


class Slideshow:
    """Fire ``advance`` every ``seconds`` seconds until cancelled.

    A timer is single-shot: when it fires, ``advance`` runs, and the owner is
    expected to call :meth:`restart` (normally by moving to the next image,
    which restarts the countdown).  Calling :meth:`restart` again — for
    instance after a manual arrow-key step — resets the countdown.

    ``seconds=None`` disables the timer; all methods then do nothing.
    """

    def __init__(
        self,
        root: tk.Misc,
        seconds: Optional[int],
        advance: Callable[[], None],
    ):
        if seconds is not None and seconds <= 0:
            raise ValueError("seconds must be a positive number of seconds")
        self._root = root
        self._seconds = seconds
        self._advance = advance
        self._job: Optional[str] = None
        self._closed = False

    @property
    def enabled(self) -> bool:
        return self._seconds is not None

    def restart(self) -> None:
        """Cancel any pending tick and start a fresh countdown."""
        self.cancel()
        if self._closed or self._seconds is None:
            return
        self._job = self._root.after(self._seconds * 1000, self._tick)

    def cancel(self) -> None:
        """Stop the timer without disabling future restarts."""
        if self._job is None:
            return
        try:
            self._root.after_cancel(self._job)
        except tk.TclError:
            pass
        self._job = None

    def close(self) -> None:
        """Cancel the timer permanently (safe to call more than once)."""
        self._closed = True
        self.cancel()

    def _tick(self) -> None:
        self._job = None
        self._advance()
