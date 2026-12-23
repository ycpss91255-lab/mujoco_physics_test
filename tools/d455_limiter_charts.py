import argparse
import json
from pathlib import Path
from statistics import median

from src.script.exp_d455_limiter import ARMS, REPEATS
from tools.plot_results import Chart, Series, render


def plot(result, output):
    runs = json.loads(result.read_text())["runs"]
    matrix = [[run for run in runs if run["arm"] == arm] for arm in ARMS]
    rounds = tuple(range(1, REPEATS + 1))
    if [(run["repeat"], run["arm"]) for run in runs] != [
            (repeat, arm) for repeat in rounds for arm in ARMS]:
        raise ValueError(f"Expected {REPEATS} complete A/B/A rounds")
    output.mkdir(parents=True, exist_ok=True)
    rates = [Series(arm, rounds, tuple(run["app_wall_hz"] for run in trials), marker="o")
             for arm, trials in zip(ARMS, matrix)]
    render(Chart("launches", "A/B/A round", "App updates per wall second", rates),
           "App rate by launch", output / "154-d455-launches.png")

    cadence = [
        Series("MuJoCo app", ARMS,
               tuple(median(run["app_wall_hz"] for run in arm) for arm in matrix)),
        Series("MuJoCo fresh depth + RGB", ARMS,
               tuple(median(run["capture_hz"] for run in arm) for arm in matrix)),
        Series("Isaac #33 app", ARMS, (53.47, 99.34, 53.63)),
    ]
    render(Chart("cadence", "Limiter arm", "Events per wall second", cadence),
           "Four D455-style pairs", output / "154-d455-cadence.png")

    readers = [
        Series(label, ARMS, tuple(median(run["readers"][mode][metric] for run in arm)
                                  for arm in matrix))
        for label, mode, metric in (("Latest polls", "latest", "poll_hz"),
                                    ("Latest fresh", "latest", "fresh_hz"),
                                    ("Blocking fresh", "blocking", "fresh_hz"))
    ]
    render(Chart("readers", "Limiter arm", "Events per wall second", readers),
           "Independent readers of the same batches", output / "154-d455-readers.png")

    tails = []
    for arm, trials in zip(ARMS, matrix):
        intervals = sorted((after[0] - before[0]) / 1e6 for run in trials
                           for before, after in zip(run["samples"], run["samples"][1:]))
        percentiles = tuple(100 * rank / len(intervals) for rank in range(1, len(intervals) + 1))
        tails.append(Series(arm, percentiles, tuple(intervals)))
    render(Chart("intervals", "Percentile", "App tick interval (ms)", tails),
           "Wall-clock interval distributions", output / "154-d455-intervals.png")

    launches = tuple(range(1, len(runs) + 1))
    startup = [Series(label, launches, tuple(run[key]["first_valid_ms"] for run in runs))
               for key, label in (("cold", "Fresh process"), ("warm", "Same-process reinitialization"))]
    render(Chart("startup", "Launch order", "First valid depth + RGB (ms)", startup),
           "First valid frame across repeated launches", output / "154-d455-startup.png")


def main():
    parser = argparse.ArgumentParser(description="Plot D455 limiter and startup evidence")
    parser.add_argument("result", type=Path)
    parser.add_argument("charts", type=Path)
    args = parser.parse_args()
    plot(args.result, args.charts)


if __name__ == "__main__":
    main()
