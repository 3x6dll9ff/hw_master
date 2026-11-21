"""Observer šablon za praćenje toka treninga.

Eksperiment (subjekat) emituje događaje, a posmatrači (logger, istorija...)
reaguju na njih, bez da eksperiment zna išta o njihovoj implementaciji.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Callable


class TrainingObserver(ABC):
    """Interfejs posmatrača."""

    @abstractmethod
    def update(self, event: str, data: dict[str, Any]) -> None:
        ...


class Subject:
    """Osnova za objekte koje je moguće posmatrati."""

    def __init__(self) -> None:
        self._observers: list[TrainingObserver] = []

    def attach(self, observer: TrainingObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: TrainingObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event: str, data: dict[str, Any] | None = None) -> None:
        for observer in list(self._observers):
            observer.update(event, dict(data or {}))


class ConsoleLogger(TrainingObserver):
    """Ispisuje događaje na standardni izlaz (ili u proslijeđenu funkciju)."""

    def __init__(self, printer: Callable[[str], None] = print) -> None:
        self._print = printer

    def update(self, event: str, data: dict[str, Any]) -> None:
        details = ", ".join(
            f"{k}={v:.4f}" if isinstance(v, float) else f"{k}={v}" for k, v in data.items()
        )
        self._print(f"[{event}] {details}")


class HistoryRecorder(TrainingObserver):
    """Pamti sve događaje – korisno za testove i kasniju analizu."""

    def __init__(self) -> None:
        self.events: list[tuple[str, dict[str, Any]]] = []

    def update(self, event: str, data: dict[str, Any]) -> None:
        self.events.append((event, data))

    @property
    def event_names(self) -> list[str]:
        return [name for name, _ in self.events]
