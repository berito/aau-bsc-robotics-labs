"""Feedback controllers. Each one turns an error into a command."""

from motion_control.common import clamp


class BangBang:
    """Full command in the direction of the error, nothing inside the dead band."""

    def __init__(self, command, dead_band=0.0):
        self.command = command
        self.dead_band = dead_band

    def update(self, error, dt):
        if error > self.dead_band:
            return self.command
        if error < -self.dead_band:
            return -self.command
        return 0.0


class PID:
    """Proportional, integral and derivative control; kp alone is a P controller.

    The command is limited to [-limit, limit]. The integral stops growing while the command is
    at its limit, so it does not wind up.
    """

    def __init__(self, kp, ki=0.0, kd=0.0, limit=float("inf")):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.limit = limit
        self.integral = 0.0
        self.previous_error = None

    def reset(self):
        """Forget the integral and the last error, before a new run of the controller."""
        self.integral = 0.0
        self.previous_error = None

    def update(self, error, dt):
        derivative = 0.0
        if self.previous_error is not None and dt > 0.0:
            derivative = (error - self.previous_error) / dt
        self.previous_error = error

        unlimited = self.kp * error + self.ki * self.integral + self.kd * derivative
        command = clamp(unlimited, -self.limit, self.limit)
        if command == unlimited and dt > 0.0:
            self.integral += error * dt
        return command


def pid_from_parameters(node, error, kind, limit):
    """The PID on one error, with the gains kp_<error>, ki_<error> and kd_<error> of the node.

    kind p keeps kp only.
    """
    kp = node.get_parameter(f"kp_{error}").value
    ki = node.get_parameter(f"ki_{error}").value if kind == "pid" else 0.0
    kd = node.get_parameter(f"kd_{error}").value if kind == "pid" else 0.0
    return PID(kp, ki, kd, limit)


def make_controller(kind, kp, ki, kd, limit):
    """The controller named by a launch parameter: bang_bang, p or pid."""
    if kind == "bang_bang":
        return BangBang(limit)
    if kind == "p":
        return PID(kp, limit=limit)
    if kind == "pid":
        return PID(kp, ki, kd, limit)
    raise ValueError(f"unknown controller '{kind}', expected bang_bang, p or pid")
