"""Bus di log/statistiche condiviso tra runner e interfaccia."""

from __future__ import annotations

import time

from PySide6.QtCore import QObject, Signal


class LogBus(QObject):
    line = Signal(str)          # riga di log (già formattata)
    error = Signal(str)         # riga di errore
    request_added = Signal(int)  # id riga attività
    request_updated = Signal(int, str, str)  # id, stato, dettaglio

    def __init__(self) -> None:
        super().__init__()
        self.counter = 0
        self.errors = 0
        self._started_at: dict[int, float] = {}

    def new_request(self, name: str) -> int:
        self.counter += 1
        self._started_at[self.counter] = time.time()
        if len(self._started_at) > 500:
            oldest = sorted(self._started_at.keys())[:-500]
            for key in oldest:
                self._started_at.pop(key, None)
        self.request_added.emit(self.counter)
        return self.counter

    def done_request(self, rid: int, state: str, detail: str = "") -> None:
        self.request_updated.emit(rid, state, detail)

    def elapsed(self, rid: int) -> str:
        started = self._started_at.get(rid)
        if not started:
            return "-"
        seconds = int(time.time() - started)
        return f"{seconds // 60}m {seconds % 60:02d}s"