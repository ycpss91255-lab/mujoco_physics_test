"""Run experiment A-219 on MuJoCo."""

from common.experiments import main

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 60
MODEL_FREE_LANES = (("A-219",),)


if __name__ == "__main__":
    raise SystemExit(main("A-219"))
