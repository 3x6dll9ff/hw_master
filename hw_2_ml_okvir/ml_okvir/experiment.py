"""Template Method šablon za tok ML eksperimenta.

`Experiment.run()` definiše fiksan redoslijed koraka:
    load_data -> split_data -> build_model -> train -> evaluate
Podklase mijenjaju pojedine korake (obavezno `load_data`), ali ne i sam tok.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Sequence

import numpy as np
from sklearn.base import BaseEstimator
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split

from .decorators import timed
from .metrics import AccuracyMetric, MetricStrategy
from .models import ModelFactory
from .observers import Subject


@dataclass
class ExperimentResult:
    model_name: str
    metrics: dict[str, float]
    timings: dict[str, float] = field(default_factory=dict)


class Experiment(Subject, ABC):
    """Apstraktni eksperiment – osnova za Template Method."""

    def __init__(
        self,
        model_name: str,
        metrics: Sequence[MetricStrategy] | None = None,
        test_size: float = 0.3,
        random_state: int = 42,
        model_params: dict[str, Any] | None = None,
    ) -> None:
        super().__init__()
        self.model_name = model_name
        self.metrics = list(metrics) if metrics else [AccuracyMetric()]
        self.test_size = test_size
        self.random_state = random_state
        self.model_params = model_params or {}
        self.model: BaseEstimator | None = None
        self.timings: dict[str, float] = {}

    # ---- Template method ---------------------------------------------------
    def run(self) -> ExperimentResult:
        """Šablonski metod: redoslijed koraka je fiksan i ne treba ga redefinisati."""
        self.notify("experiment_started", {"model": self.model_name})
        X, y = self.load_data()
        X_train, X_test, y_train, y_test = self.split_data(X, y)
        self.model = self.build_model()
        self.train(X_train, y_train)
        scores = self.evaluate(X_test, y_test)
        result = ExperimentResult(self.model_name, scores, dict(self.timings))
        self.notify("experiment_finished", {"model": self.model_name, **scores})
        return result

    # ---- Koraci (apstraktni i podrazumijevani) -----------------------------
    @abstractmethod
    def load_data(self) -> tuple[np.ndarray, np.ndarray]:
        """Učitava podatke – implementira svaka konkretna podklasa."""

    def split_data(self, X, y):
        return train_test_split(
            X, y, test_size=self.test_size, random_state=self.random_state, stratify=y
        )

    def build_model(self) -> BaseEstimator:
        return ModelFactory.create(self.model_name, **self.model_params)

    @timed
    def train(self, X_train, y_train) -> None:
        self.notify("training_started", {"model": self.model_name, "n_samples": len(X_train)})
        self.model.fit(X_train, y_train)
        self.notify("training_finished", {"model": self.model_name})

    @timed
    def evaluate(self, X_test, y_test) -> dict[str, float]:
        y_pred = self.model.predict(X_test)
        scores: dict[str, float] = {}
        for metric in self.metrics:
            value = metric.compute(y_test, y_pred)
            scores[metric.name] = value
            self.notify("metric_computed", {"metric": metric.name, "value": value})
        return scores


class IrisExperiment(Experiment):
    """Konkretan eksperiment nad skupom podataka iris."""

    def load_data(self):
        data = load_iris()
        self.notify("data_loaded", {"dataset": "iris", "n_samples": len(data.target)})
        return data.data, data.target
