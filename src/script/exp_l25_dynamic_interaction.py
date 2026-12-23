"""Run the dynamic experiment on MuJoCo."""

from common.experiments import main

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 130
MODEL_FREE_LANES = (
    ("D1", "--mode", "push"),
    ("D2", "--mode", "carry"),
    ("D2-fine", "--mode", "carry-fine"),
    ("D1-viz", "--mode", "viz"),
)


if __name__ == "__main__":
    raise SystemExit(main("dynamic"))
