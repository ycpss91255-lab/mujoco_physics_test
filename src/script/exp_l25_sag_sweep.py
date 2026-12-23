"""Run experiment A-212 on MuJoCo."""

from common.experiments import main

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 20
MODEL_FREE_LANES = (("A-212",),)


if __name__ == "__main__":
    raise SystemExit(main("A-212"))
