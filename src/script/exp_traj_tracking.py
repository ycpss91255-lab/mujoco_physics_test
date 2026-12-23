"""Run experiment A-216 on MuJoCo."""

from common.experiments import main

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 50
MODEL_FREE_LANES = (("A-216",),)


if __name__ == "__main__":
    raise SystemExit(main("A-216"))
