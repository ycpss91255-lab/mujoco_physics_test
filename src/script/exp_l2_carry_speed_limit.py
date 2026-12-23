"""Run experiment B-218 on MuJoCo."""

from common.experiments import main

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 80
MODEL_FREE_LANES = (("B-218",),)


if __name__ == "__main__":
    raise SystemExit(main("B-218"))
