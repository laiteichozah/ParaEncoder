"""Terminal-only progress display; no package dependencies or stdout writes."""
from __future__ import annotations

import os
import shutil
import sys
import threading


class ProgressDisplay:
    """A heartbeat for indeterminate work and real processed-file counts for batches.

    Progress is purely optional UI: it is silent when stderr is redirected, and
    rendering trouble never changes a conversion result.
    """

    def __init__(self, title: str, *, stream=None):
        self.title = title
        self.stream = sys.stderr if stream is None else stream
        self.enabled = bool(getattr(self.stream, "isatty", lambda: False)())
        self._done = self._total = None
        self._phase = "Starting"
        self._tick = 0
        self._last_length = 0
        self._stop = threading.Event()
        self._lock = threading.Lock()
        self._thread = None

    def _width(self):
        try:
            columns = os.get_terminal_size(self.stream.fileno()).columns
            if columns > 0:
                return max(1, columns - 1)
        except (AttributeError, OSError, ValueError):
            pass
        return max(1, shutil.get_terminal_size((80, 24)).columns - 1)

    def _line(self, *, final=False, stopped=False):
        phase = ("Stopped" if stopped else "Finished") if final else self._phase
        if self._total is None:
            marker = "" if final else "|/-\\"[self._tick % 4] + " "
            return f"{marker}{self.title}: {phase}"
        if not self._total:
            return f"{self.title}: 0/0 (no files)" if final and not stopped else f"{self.title}: 0/0 - {phase}"
        percent = self._done * 100 // self._total
        marker = "" if final else "|/-\\"[self._tick % 4] + " "
        prefix = f"{marker}{self.title}: {self._done}/{self._total} processed ({percent}%)"
        width = min(18, self._width() - len(prefix) - len(phase) - 5)
        if width >= 4:
            filled = self._done * width // self._total
            prefix += " [" + "#" * filled + "-" * (width - filled) + "]"
        return f"{prefix} - {phase}"

    def _draw(self, *, final=False, stopped=False):
        if not self.enabled:
            return
        try:
            line = self._line(final=final, stopped=stopped)[:self._width()]
            self.stream.write("\r" + line.ljust(self._last_length))
            self._last_length = len(line)
            if final:
                self.stream.write("\n")
            self.stream.flush()
        except (OSError, UnicodeError, ValueError):
            self.enabled = False

    def _heartbeat(self):
        while not self._stop.wait(0.25):
            with self._lock:
                self._tick += 1
                self._draw()

    def __enter__(self):
        if self.enabled:
            self._draw()
            self._thread = threading.Thread(target=self._heartbeat, daemon=True)
            self._thread.start()
        return self

    def phase(self, label: str):
        if not self.enabled:
            return
        with self._lock:
            self._phase = label
            self._draw()

    def batch(self, done: int, total: int | None, phase: str):
        if not self.enabled:
            return
        with self._lock:
            self._done, self._total, self._phase = done, total, phase
            self._draw()

    def __exit__(self, exc_type, exc_value, traceback):
        self._stop.set()
        if self._thread is not None:
            self._thread.join()
        with self._lock:
            self._draw(final=True, stopped=exc_type is not None)
        return False
