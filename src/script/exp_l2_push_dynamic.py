"""Run experiment B-220 on MuJoCo."""

from common.experiments import main

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 90
MODEL_FREE_LANES = (("B-220",),)


if __name__ == "__main__":
    raise SystemExit(main("B-220"))
