"""Run experiment P0 on MuJoCo."""

from common.experiments import main

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 10
MODEL_FREE_LANES = (("P0",),)


if __name__ == "__main__":
    raise SystemExit(main("P0"))
