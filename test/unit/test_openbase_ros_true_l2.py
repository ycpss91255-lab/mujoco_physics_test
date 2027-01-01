import math

import pytest

from src.script.exp_openbase_ros_true_l2 import wheel_rates


@pytest.mark.parametrize(("twist", "expected"), [
    ((0.5, 0, 0), (-0.25, 0.5, -0.25)),
    ((0, 0.3, 0), (-0.15 * math.sqrt(3), 0, 0.15 * math.sqrt(3))),
    ((0, 0, 1), (0.04, 0.04, 0.04)),
])
def test_wheel_rates_follow_upstream_omni_kinematics(twist, expected):
    assert wheel_rates(twist) == pytest.approx(tuple(speed / 0.01905 for speed in expected))


def test_local_openbase_model_has_passive_rollers():
    from src.script.exp_openbase_ros_true_l2 import WHEELS, model_path

    path = model_path()
    if not path.is_file():
        pytest.skip("needs local models: tmp/mujoco_physics_test-167/openbase-167.xml")
    mujoco = pytest.importorskip("mujoco")
    model = mujoco.MjModel.from_xml_path(str(path))
    assert model.nu == 3
    assert model.njnt == 28
    assert model.jnt_type[model.joint("chassis").id] == mujoco.mjtJoint.mjJNT_FREE
    assert {model.actuator(i).name for i in range(model.nu)} == set(WHEELS)


def test_openbase_requires_local_models():
    from src.script import exp_openbase_ros_true_l2 as lane

    assert getattr(lane, "REQUIRES_LOCAL_MODELS", False) is True
