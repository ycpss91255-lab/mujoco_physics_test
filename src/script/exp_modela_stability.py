"""Run the #94 experiment on MuJoCo."""

from common.experiments import main

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 180
MODEL_FREE_LANES = (("#94",),)
LOCAL_VARIANTS = ((20, "--local-model"),)


if __name__ == "__main__":
    raise SystemExit(main("#94"))
