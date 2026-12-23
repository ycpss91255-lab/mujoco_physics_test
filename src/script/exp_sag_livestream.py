from pathlib import Path

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 250
MODEL_FREE_LANES = (("sag-livestream",),)


def target_at(time_s):
    return 0.3 if time_s % 5 >= 1 else 0.0


def driver_class():
    import mujoco
    from mj_devkit.driver import MjDriver

    class SagDriver(MjDriver):
        MODEL = Path(__file__).with_name("scenes") / "a212_livestream.xml"

        def setup(self, model, data):
            mujoco.set_mjcb_control(self.control)

        @staticmethod
        def control(model, data):
            data.ctrl[0] = target_at(data.time)

        def shutdown(self):
            mujoco.set_mjcb_control(None)

    return SagDriver


if __name__ == "__main__":
    raise SystemExit(driver_class()().run())
