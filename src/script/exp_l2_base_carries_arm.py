"""Run the C-229 experiment on MuJoCo."""

from common.experiments import main

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 120
MODEL_FREE_LANES = (("C-229",),)


if __name__ == "__main__":
    raise SystemExit(main("C-229"))
