"""Revision C flat-floor detector. Distances in metres, angles in radians."""
import math

PITCH = math.radians(6)
HEIGHT = .115
# Frozen dock calibration for this simulated renderer alone. Never learn
# a new zero from a moving scan, which could erase a real obstacle.
DOCK_BIAS = .004
TRIP_MARGIN = .003
MIN_RISE = DOCK_BIAS + TRIP_MARGIN
BEAMS = 3


def profile(scan, level, bias=0.):
    """Peak rise supported by adjacent rays. Reject walls marked by the low fan."""
    support = []
    peak = 0.
    for i,d in enumerate(scan.ranges):
        a = scan.angle_min + i*scan.angle_increment
        h = HEIGHT - bias - d*math.cos(a)*math.sin(PITCH)
        if not (math.isfinite(d) and .07 <= d <= 2.4 and abs(d*math.sin(a)) < .325 and 0 < h < .045):
            support.clear()
            continue
        if level is not None and level.angle_increment > 0:
            k = round((a-level.angle_min)/level.angle_increment)
            if any(0 < z < d+.18 for z in level.ranges[max(k-5,0):k+6]):
                support.clear()
                continue
        support.append(h)
        if len(support) >= BEAMS:
            peak = max(peak, min(support))
            support.pop(0)
    return peak
