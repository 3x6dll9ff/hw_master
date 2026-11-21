"""Demonstracija okvira na skupu podataka iris.

Pokretanje:  python demo.py
"""
from ml_okvir import (
    AccuracyMetric,
    ConsoleLogger,
    F1Metric,
    IrisExperiment,
    ModelFactory,
    PrecisionMetric,
    RecallMetric,
)


def main() -> None:
    metrics = [AccuracyMetric(), PrecisionMetric(), RecallMetric(), F1Metric()]
    logger = ConsoleLogger()
    results = []

    for name in ModelFactory.available():
        print(f"\n=== Model: {name} ===")
        experiment = IrisExperiment(model_name=name, metrics=metrics)
        experiment.attach(logger)
        results.append(experiment.run())

    print("\n=== Sažetak ===")
    header = f"{'model':<8}" + "".join(f"{m.name:>11}" for m in metrics) + f"{'train [ms]':>12}"
    print(header)
    print("-" * len(header))
    for r in results:
        row = f"{r.model_name:<8}" + "".join(f"{r.metrics[m.name]:>11.4f}" for m in metrics)
        row += f"{r.timings['train'] * 1000:>12.2f}"
        print(row)


if __name__ == "__main__":
    main()
