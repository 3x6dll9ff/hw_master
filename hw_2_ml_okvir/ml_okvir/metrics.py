"""Strategy šablon za metrike.

Svaka metrika je zasebna strategija sa istim interfejsom `compute(y_true, y_pred)`,
pa eksperiment može da radi sa bilo kojom kombinacijom metrika.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Sequence

from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score


class MetricStrategy(ABC):
    """Apstraktna strategija za računanje metrike."""

    name: str = "metric"

    @abstractmethod
    def compute(self, y_true: Sequence, y_pred: Sequence) -> float:
        ...

    def __repr__(self) -> str:
        return f"{type(self).__name__}()"


class AccuracyMetric(MetricStrategy):
    name = "accuracy"

    def compute(self, y_true, y_pred) -> float:
        return float(accuracy_score(y_true, y_pred))


class PrecisionMetric(MetricStrategy):
    name = "precision"

    def __init__(self, average: str = "macro") -> None:
        self.average = average

    def compute(self, y_true, y_pred) -> float:
        return float(precision_score(y_true, y_pred, average=self.average, zero_division=0))


class RecallMetric(MetricStrategy):
    name = "recall"

    def __init__(self, average: str = "macro") -> None:
        self.average = average

    def compute(self, y_true, y_pred) -> float:
        return float(recall_score(y_true, y_pred, average=self.average, zero_division=0))


class F1Metric(MetricStrategy):
    name = "f1"

    def __init__(self, average: str = "macro") -> None:
        self.average = average

    def compute(self, y_true, y_pred) -> float:
        return float(f1_score(y_true, y_pred, average=self.average, zero_division=0))


_METRICS: dict[str, type[MetricStrategy]] = {
    cls.name: cls for cls in (AccuracyMetric, PrecisionMetric, RecallMetric, F1Metric)
}


def get_metric(name: str) -> MetricStrategy:
    """Vraća instancu metrike po imenu."""
    try:
        return _METRICS[name.lower()]()
    except KeyError:
        raise ValueError(f"Nepoznata metrika '{name}'. Dostupne: {sorted(_METRICS)}") from None
