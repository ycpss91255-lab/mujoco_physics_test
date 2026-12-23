"""Run experiment A-227 on MuJoCo."""

from common.experiments import main

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 30
MODEL_FREE_LANES = (("A-227",),)


if __name__ == "__main__":
    raise SystemExit(main("A-227"))
