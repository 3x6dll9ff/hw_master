# Mini projekat 2: Okvir za ML eksperimente

Mali okvir za ML eksperimente na skupu iris, izgrađen oko pet projektnih šablona.

- `ml_okvir/`: paket sa šablonima
- `demo.py`: pokreće tri modela sa četiri metrike
- `tests/test_okvir.py`: pytest testovi

## Dizajn

| Šablon | Gdje | Šta rješava |
|---|---|---|
| **Factory** | `ModelFactory` | Model se kreira po imenu (`linear`, `tree`, `knn`); novi se dodaje sa `@register`. |
| **Strategy** | `MetricStrategy` | Metrike (accuracy, precision, recall, f1) su zamjenjive. |
| **Observer** | `Subject`, `TrainingObserver` | Eksperiment šalje događaje, a `ConsoleLogger` i `HistoryRecorder` ih prate. |
| **Template Method** | `Experiment.run()` | Fiksan tok `load_data → split_data → build_model → train → evaluate`. |
| **Decorator** | `@timed` | Mjeri vrijeme za `train` i `evaluate`. |

```mermaid
classDiagram
    class ModelFactory {
        +create(name, **params)$
        +available()$
        +register(name)$
        +unregister(name)$
    }
    class MetricStrategy {
        <<abstract>>
        +compute(y_true, y_pred)* float
    }
    MetricStrategy <|-- AccuracyMetric
    MetricStrategy <|-- PrecisionMetric
    MetricStrategy <|-- RecallMetric
    MetricStrategy <|-- F1Metric

    class Subject {
        +attach(observer)
        +detach(observer)
        +notify(event, data)
    }
    class TrainingObserver {
        <<interface>>
        +update(event, data)*
    }
    TrainingObserver <|.. ConsoleLogger
    TrainingObserver <|.. HistoryRecorder
    Subject o-- TrainingObserver

    class Experiment {
        <<abstract>>
        +run() ExperimentResult
        +load_data()*
        +train() «@timed»
        +evaluate() «@timed»
    }
    Subject <|-- Experiment
    Experiment <|-- IrisExperiment
    Experiment o-- MetricStrategy
    Experiment ..> ModelFactory
    Experiment ..> ExperimentResult
```

## Pokretanje

Iz korijena repozitorijuma:

```bash
python3 -m venv .venv
.venv/bin/pip install -r hw_2_ml_okvir/requirements.txt
.venv/bin/pytest hw_2_ml_okvir
cd hw_2_ml_okvir && ../.venv/bin/python demo.py
```

Rezultat `demo.py`:

```
model      accuracy  precision     recall         f1  train [ms]
knn          0.9778     0.9792     0.9778     0.9778        1.09
linear       0.9333     0.9345     0.9333     0.9333       23.85
tree         0.9333     0.9444     0.9333     0.9327        1.00
```

19 testova pokriva svih pet šablona, uključujući tačnost > 0.85 na iris za sva tri modela.

## Rad sa AI

Kod sam pisao zajedno sa AI asistentom, uz razumijevanje funkcija i biblioteka koje smo koristili. Asistent je davao savjete, pregledao kod i pokretao testove. Nacrt ovog README-a takođe je napravio asistent.
