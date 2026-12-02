from __future__ import annotations

import pytest

from foggy_vision_viewer.slideshow import Slideshow


class FakeRoot:
    """Minimal stand-in for the Tk ``after``/``after_cancel`` interface."""

    def __init__(self) -> None:
        self.jobs: dict[str, tuple[int, object]] = {}
        self._next_id = 0

    def after(self, milliseconds, callback):
        self._next_id += 1
        job = str(self._next_id)
        self.jobs[job] = (milliseconds, callback)
        return job

    def after_cancel(self, job):
        self.jobs.pop(job, None)

    def fire(self):
        """Run the single pending callback and return its delay."""
        job = next(iter(self.jobs))
        milliseconds, callback = self.jobs.pop(job)
        callback()
        return milliseconds


def test_restart_fires_after_interval():
    root = FakeRoot()
    fired = []
    slideshow = Slideshow(root, 5, lambda: fired.append(True))
    slideshow.restart()
    assert len(root.jobs) == 1
    assert root.fire() == 5000
    assert fired == [True]
    assert not root.jobs


def test_restart_replaces_the_pending_tick():
    root = FakeRoot()
    slideshow = Slideshow(root, 2, lambda: None)
    slideshow.restart()
    slideshow.restart()
    assert len(root.jobs) == 1


def test_cancel_stops_the_timer():
    root = FakeRoot()
    slideshow = Slideshow(root, 1, lambda: None)
    slideshow.restart()
    slideshow.cancel()
    assert not root.jobs


def test_close_prevents_future_restarts():
    root = FakeRoot()
    slideshow = Slideshow(root, 1, lambda: None)
    slideshow.close()
    slideshow.restart()
    assert not root.jobs


def test_disabled_slideshow_never_schedules():
    root = FakeRoot()
    slideshow = Slideshow(root, None, lambda: None)
    assert not slideshow.enabled
    slideshow.restart()
    assert not root.jobs


def test_non_positive_seconds_rejected():
    with pytest.raises(ValueError):
        Slideshow(FakeRoot(), 0, lambda: None)
