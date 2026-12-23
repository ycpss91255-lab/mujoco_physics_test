"""Run experiment B-215 on MuJoCo."""

from common.experiments import main

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 70
MODEL_FREE_LANES = (("B-215",),)


if __name__ == "__main__":
    raise SystemExit(main("B-215"))
