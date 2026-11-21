"""Factory šablon za kreiranje ML modela.

Klijentski kod traži model po imenu ("linear", "tree", "knn") i ne mora
da zna koje konkretne scikit-learn klase stoje iza tih imena.
Novi modeli se dodaju registracijom, bez izmjene postojećeg koda (Open/Closed).
"""
from __future__ import annotations

from typing import Any, Callable

from sklearn.base import BaseEstimator
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

ModelBuilder = Callable[..., BaseEstimator]


class ModelFactory:
    """Fabrika modela zasnovana na registru imena -> funkcija koja gradi model."""

    _registry: dict[str, ModelBuilder] = {}

    @classmethod
    def register(cls, name: str) -> Callable[[ModelBuilder], ModelBuilder]:
        """Dekorator za registraciju novog tipa modela pod datim imenom."""

        def wrapper(builder: ModelBuilder) -> ModelBuilder:
            key = name.lower()
            if key in cls._registry:
                raise ValueError(f"Model '{name}' je već registrovan.")
            cls._registry[key] = builder
            return builder

        return wrapper

    @classmethod
    def create(cls, name: str, **params: Any) -> BaseEstimator:
        """Kreira novi (netrenirani) model. Parametri se prosljeđuju konstruktoru."""
        key = name.lower()
        if key not in cls._registry:
            raise ValueError(
                f"Nepoznat model '{name}'. Dostupni: {', '.join(cls.available())}"
            )
        return cls._registry[key](**params)

    @classmethod
    def available(cls) -> list[str]:
        return sorted(cls._registry)

    @classmethod
    def unregister(cls, name: str) -> None:
        cls._registry.pop(name.lower(), None)


# --- Ugrađeni modeli -------------------------------------------------------

@ModelFactory.register("linear")
def _build_linear(**params: Any) -> BaseEstimator:
    # Logistička regresija je linearni klasifikator (iris je klasifikacioni problem).
    params.setdefault("max_iter", 1000)
    return LogisticRegression(**params)


@ModelFactory.register("tree")
def _build_tree(**params: Any) -> BaseEstimator:
    params.setdefault("random_state", 42)
    return DecisionTreeClassifier(**params)


@ModelFactory.register("knn")
def _build_knn(**params: Any) -> BaseEstimator:
    params.setdefault("n_neighbors", 5)
    return KNeighborsClassifier(**params)
