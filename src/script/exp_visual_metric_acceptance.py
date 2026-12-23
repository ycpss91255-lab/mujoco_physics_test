"""Run the #209 experiment on MuJoCo."""

from common.experiments import main

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 170
MODEL_FREE_LANES = (("#209",),)


if __name__ == "__main__":
    raise SystemExit(main("#209"))
