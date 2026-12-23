"""Run experiment A-189 on MuJoCo."""

from common.experiments import main

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 40
MODEL_FREE_LANES = (("A-189",),)


if __name__ == "__main__":
    raise SystemExit(main("A-189"))
