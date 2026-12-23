"""Review a small, de-identified set of UR5e approach and grasp outcomes.

Run with Python 3.9+ from any directory. No ROS, robot connection or third-party
packages are required. Every row describes one executed sequence.
"""
import argparse
import csv
import math
from dataclasses import dataclass
from pathlib import Path

DEFAULT = Path(__file__).with_name("trials.csv")
RADIUS_MM = 30.0
STAGES = {
    "retracted": "Released and retracted",
    "descent_stop": "Stopped during descent",
    "pre_lift_stop": "Stopped before lift",
}


@dataclass(frozen=True)
class Trial:
    trial: str
    initial_mm: float
    revised_mm: float
    stage: str

    def __post_init__(self):
        if not self.trial or self.stage not in STAGES:
            raise ValueError(f"Unknown trial or stage: {self!r}")
        if any(not math.isfinite(v) or v < 0 for v in (self.initial_mm, self.revised_mm)):
            raise ValueError(f"Invalid distance in {self.trial}")

    def membership(self, radius_mm=RADIUS_MM):
        """Evaluate both centres at the same recorded tool position."""
        if not math.isfinite(radius_mm) or radius_mm <= 0:
            raise ValueError("The radius must be a finite positive number.")
        return self.initial_mm <= radius_mm, self.revised_mm <= radius_mm


def read_trials(path):
    trials = []
    seen = set()
    with Path(path).open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            trial = Trial(row["trial"], float(row["initial_mm"]),
                          float(row["revised_mm"]), row["stage"])
            if trial.trial in seen:
                raise ValueError(f"Repeated trial: {trial.trial}")
            seen.add(trial.trial)
            trials.append(trial)
    if not trials:
        raise ValueError("No executed trials in the table.")
    return trials


def summary(trials, radius_mm=RADIUS_MM):
    checks = [t.membership(radius_mm) for t in trials]
    return {
        "inside_initial": sum(a for a, _ in checks),
        "inside_revised": sum(b for _, b in checks),
        "changed": sum(a != b for a, b in checks),
        "retracted": sum(t.stage == "retracted" for t in trials),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT)
    parser.add_argument("--radius-mm", type=float, default=RADIUS_MM,
                        help="Offline sensitivity check only. Recorded outcomes stay fixed.")
    args = parser.parse_args()
    try:
        trials = read_trials(args.csv)
        totals = summary(trials, args.radius_mm)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(f"Offline region check at {args.radius_mm:g} mm")
    print("Run     First (mm)   Revised (mm)    Changed    Recorded outcome")
    for t in trials:
        a, b = t.membership(args.radius_mm)
        changed = "yes" if a != b else "no"
        print(f"{t.trial:6}  {t.initial_mm:10.3f}   {t.revised_mm:12.3f}    {changed:10} {STAGES[t.stage]}")
    for label, count in totals.items():
        print(f"{label:16} {count}/{len(trials)}")


if __name__ == "__main__":
    main()
