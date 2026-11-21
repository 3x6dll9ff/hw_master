"""Decorator šablon za mjerenje vremena izvršavanja."""
from __future__ import annotations

import functools
import time
from typing import Any, Callable, TypeVar

F = TypeVar("F", bound=Callable[..., Any])


def timed(func: F) -> F:
    """Mjeri trajanje poziva funkcije.

    - trajanje posljednjeg poziva čuva se u `wrapper.last_duration`;
    - ako je prvi argument objekat sa rječnikom `timings` (npr. eksperiment),
      trajanje se upisuje i tamo pod imenom funkcije.
    Ponašanje originalne funkcije (argumenti, povratna vrijednost) se ne mijenja.
    """

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            duration = time.perf_counter() - start
            wrapper.last_duration = duration  # type: ignore[attr-defined]
            if args and isinstance(getattr(args[0], "timings", None), dict):
                args[0].timings[func.__name__] = duration

    wrapper.last_duration = None  # type: ignore[attr-defined]
    return wrapper  # type: ignore[return-value]
