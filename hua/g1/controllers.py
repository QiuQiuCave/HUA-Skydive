# Modified from HUA for the standalone HUA Skydive console. See NOTICE.md.
"""Shared controller selection. Load optional native dependencies only on demand."""

from .five_point.assets import LEGACY_NAME

MOTION = "motion"
FIVE_POINT = "five-point"
CONTROLLERS = (MOTION, FIVE_POINT)


def normalize_controller(name):
    if name == LEGACY_NAME:
        return FIVE_POINT
    if name not in CONTROLLERS:
        raise ValueError("Choose motion or five-point")
    return name


def five_point():
    from .five_point import geometry

    return geometry


def body_factory(name):
    if normalize_controller(name) == FIVE_POINT:
        from .five_point.body import open_body
    else:
        from .dialogue_body import open_body

    return open_body
