import math

from motion_control.controllers import PID, BangBang
from motion_control.kinematics import integrate_pose, twist_to_wheels, wheels_to_twist

RADIUS = 0.08
SEPARATION = 0.34


def test_wheels_and_twist_are_inverse():
    v, w = 0.3, -0.7
    left, right = twist_to_wheels(v, w, RADIUS, SEPARATION)
    v_back, w_back = wheels_to_twist(left, right, RADIUS, SEPARATION)
    assert math.isclose(v_back, v) and math.isclose(w_back, w)


def test_equal_wheels_drive_straight():
    v, w = wheels_to_twist(2.0, 2.0, RADIUS, SEPARATION)
    assert math.isclose(v, 0.16) and w == 0.0


def test_opposite_wheels_turn_on_the_spot():
    v, w = wheels_to_twist(-1.0, 1.0, RADIUS, SEPARATION)
    assert v == 0.0 and w > 0.0


def test_integration_drives_a_circle():
    v, w, steps = 0.2, 0.25, 1000
    dt = 2 * math.pi / w / steps
    pose = (0.0, 0.0, 0.0)
    for _ in range(steps):
        pose = integrate_pose(*pose, v, w, dt)
    assert math.isclose(pose[0], 0.0, abs_tol=1e-6) and math.isclose(pose[1], 0.0, abs_tol=1e-6)


def test_bang_bang_follows_the_sign_of_the_error():
    controller = BangBang(0.3, dead_band=0.05)
    assert controller.update(1.0, 0.1) == 0.3
    assert controller.update(-1.0, 0.1) == -0.3
    assert controller.update(0.01, 0.1) == 0.0


def test_pid_limits_its_command_and_stops_the_integral():
    controller = PID(1.0, ki=1.0, limit=0.5)
    for _ in range(100):
        assert controller.update(10.0, 0.1) == 0.5
    assert controller.integral == 0.0
