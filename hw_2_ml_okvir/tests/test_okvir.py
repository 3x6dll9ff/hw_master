import time

import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

from ml_okvir import (
    AccuracyMetric,
    ConsoleLogger,
    Experiment,
    F1Metric,
    HistoryRecorder,
    IrisExperiment,
    ModelFactory,
    PrecisionMetric,
    get_metric,
    timed,
)


# ---------------- Factory ----------------

@pytest.mark.parametrize(
    "name, expected",
    [("linear", LogisticRegression), ("tree", DecisionTreeClassifier), ("knn", KNeighborsClassifier)],
)
def test_factory_kreira_ispravan_tip(name, expected):
    assert isinstance(ModelFactory.create(name), expected)


def test_factory_prosljedjuje_parametre():
    model = ModelFactory.create("knn", n_neighbors=3)
    assert model.n_neighbors == 3


def test_factory_nepoznat_model_baca_gresku():
    with pytest.raises(ValueError, match="Nepoznat model"):
        ModelFactory.create("neuronska_mreza")


def test_factory_registracija_novog_modela():
    from sklearn.naive_bayes import GaussianNB

    @ModelFactory.register("nb_test")
    def _build(**params):
        return GaussianNB(**params)

    try:
        assert "nb_test" in ModelFactory.available()
        assert isinstance(ModelFactory.create("nb_test"), GaussianNB)
    finally:
        ModelFactory.unregister("nb_test")


# ---------------- Strategy ----------------

def test_accuracy_strategija():
    assert AccuracyMetric().compute([0, 1, 1, 0], [0, 1, 0, 0]) == pytest.approx(0.75)


def test_savrseno_predvidjanje_daje_jedinice():
    y = [0, 1, 2, 2, 1, 0]
    for metric in (AccuracyMetric(), PrecisionMetric(), F1Metric()):
        assert metric.compute(y, y) == pytest.approx(1.0)


def test_get_metric_po_imenu():
    assert isinstance(get_metric("F1"), F1Metric)
    with pytest.raises(ValueError):
        get_metric("auc_xyz")


# ---------------- Observer ----------------

def test_observer_prima_dogadjaje_u_ispravnom_redoslijedu():
    history = HistoryRecorder()
    exp = IrisExperiment("tree", metrics=[AccuracyMetric(), F1Metric()])
    exp.attach(history)
    exp.run()
    assert history.event_names == [
        "experiment_started",
        "data_loaded",
        "training_started",
        "training_finished",
        "metric_computed",
        "metric_computed",
        "experiment_finished",
    ]


def test_detach_uklanja_posmatraca():
    history = HistoryRecorder()
    exp = IrisExperiment("knn")
    exp.attach(history)
    exp.detach(history)
    exp.run()
    assert history.events == []


def test_console_logger_formatira_poruku():
    lines = []
    ConsoleLogger(printer=lines.append).update("metric_computed", {"metric": "f1", "value": 0.5})
    assert lines == ["[metric_computed] metric=f1, value=0.5000"]


# ---------------- Decorator ----------------

def test_timed_mjeri_vrijeme_i_cuva_rezultat():
    @timed
    def spora_funkcija(x):
        time.sleep(0.02)
        return x * 2

    assert spora_funkcija(21) == 42
    assert spora_funkcija.last_duration >= 0.02
    assert spora_funkcija.__name__ == "spora_funkcija"


def test_timed_upisuje_u_timings_eksperimenta():
    exp = IrisExperiment("linear")
    result = exp.run()
    assert set(result.timings) == {"train", "evaluate"}
    assert all(t > 0 for t in result.timings.values())


# ---------------- Template Method + iris ----------------

@pytest.mark.parametrize("name", ["linear", "tree", "knn"])
def test_iris_demonstracija_postize_dobru_tacnost(name):
    result = IrisExperiment(name, metrics=[AccuracyMetric(), F1Metric()]).run()
    assert result.model_name == name
    assert result.metrics["accuracy"] > 0.85
    assert 0.0 <= result.metrics["f1"] <= 1.0


def test_template_method_radi_sa_drugim_skupom_podataka():
    class SinteticniEksperiment(Experiment):
        def load_data(self):
            rng = np.random.default_rng(0)
            X = np.vstack([rng.normal(-3, 1, (50, 2)), rng.normal(3, 1, (50, 2))])
            y = np.array([0] * 50 + [1] * 50)
            return X, y

    result = SinteticniEksperiment("knn").run()
    assert result.metrics["accuracy"] == pytest.approx(1.0)


def test_experiment_je_apstraktan():
    with pytest.raises(TypeError):
        Experiment("tree")  # load_data nije implementiran
