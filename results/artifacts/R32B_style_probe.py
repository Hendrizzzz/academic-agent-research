#!/usr/bin/env python3
"""
R32B synthetic contamination probe.

Purpose:
Show why a single global writing-style profile can be distorted when a student's
history mixes genres and co-authored/group artifacts. No real student text is used.

Run:
    python results/artifacts/R32B_style_probe.py
"""

from dataclasses import dataclass
from statistics import mean


@dataclass(frozen=True)
class Sample:
    sample_id: str
    genre: str
    authorship: str  # "solo" or "group"
    sentence_len: float
    first_person_rate: float
    contraction_rate: float
    formal_marker_rate: float


SAMPLES = [
    Sample("r1", "reflection", "solo", 10.5, .16, .06, .03),
    Sample("r2", "reflection", "solo", 12.0, .13, .05, .04),
    Sample("r3", "reflection", "solo", 11.2, .15, .07, .02),
    Sample("r4", "reflection", "solo", 9.8, .18, .08, .03),
    Sample("r5", "reflection", "solo", 12.4, .12, .05, .05),
    Sample("t1", "technical", "solo", 18.2, .02, .00, .19),
    Sample("t2", "technical", "solo", 16.8, .01, .01, .16),
    Sample("t3", "technical", "solo", 20.1, .00, .00, .22),
    Sample("t4", "technical", "solo", 17.4, .01, .01, .18),
    Sample("g1", "technical", "group", 26.0, .00, .00, .38),
    Sample("g2", "presentation", "group", 7.0, .00, .00, .28),
    Sample("g3", "reflection", "group", 22.0, .02, .00, .30),
]

FEATURES = (
    "sentence_len",
    "first_person_rate",
    "contraction_rate",
    "formal_marker_rate",
)
SCALES = {
    "sentence_len": 20.0,
    "first_person_rate": .20,
    "contraction_rate": .10,
    "formal_marker_rate": .40,
}


def profile(samples):
    return {f: mean(getattr(s, f) for s in samples) for f in FEATURES}


def normalized_mae(candidate, target):
    return mean(abs(candidate[f] - target[f]) / SCALES[f] for f in FEATURES)


def main():
    holdout_ids = {"r4", "r5"}
    train = [s for s in SAMPLES if s.sample_id not in holdout_ids]
    holdout = [s for s in SAMPLES if s.sample_id in holdout_ids]
    target = profile(holdout)

    candidates = {
        "global_all_history": profile(train),
        "solo_all_genres": profile([s for s in train if s.authorship == "solo"]),
        "task_matched_solo": profile(
            [s for s in train if s.authorship == "solo" and s.genre == "reflection"]
        ),
    }

    print("R32B synthetic style contamination probe")
    print("holdout=2 solo reflection fixtures; train=10 mixed-history fixtures")
    print("metric=normalized mean absolute error (lower is better)")
    for name, candidate in candidates.items():
        print(f"{name}: {normalized_mae(candidate, target):.4f}")

    assert normalized_mae(candidates["task_matched_solo"], target) < (
        normalized_mae(candidates["global_all_history"], target) / 2
    )
    print("PASS: provenance+task filtering beat the naive global profile by >2x.")


if __name__ == "__main__":
    main()
