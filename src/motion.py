"""Align KITTI camera frames to distance travelled in the OXTS stream."""

from bisect import bisect_right
from datetime import datetime
from decimal import Decimal
from itertools import pairwise
from math import asin, cos, radians, sin, sqrt


MAX_EXTRAPOLATION_S = 0.1


def timestamp_seconds(text):
    whole, fraction = text.split(".")
    elapsed = datetime.fromisoformat(whole) - datetime(1970, 1, 1)
    return Decimal(elapsed.days * 86400 + elapsed.seconds) + Decimal("0." + fraction)


def distance_m(left, right):
    lat1, lon1 = map(radians, left)
    lat2, lon2 = map(radians, right)
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * 6_371_000 * asin(sqrt(min(a, 1)))


def read_motion(archive, drive_path):
    timestamps = [timestamp_seconds(line) for line in
                  archive.read(f"{drive_path}/oxts/timestamps.txt").decode().splitlines()]
    position_by_time = {}
    for index, timestamp in enumerate(timestamps):
        row = archive.read(f"{drive_path}/oxts/data/{index:010d}.txt").split()
        position = tuple(map(float, row[:2]))
        if position_by_time.setdefault(timestamp, position) != position:
            raise ValueError(f"Conflicting OXTS coordinates at {timestamp}: {drive_path}")
    timestamps = sorted(position_by_time)
    if len(timestamps) < 2:
        raise ValueError(f"Invalid OXTS timeline: {drive_path}")
    positions = [position_by_time[timestamp] for timestamp in timestamps]
    distances = [0.0]
    for left, right in pairwise(positions):
        distances.append(distances[-1] + distance_m(left, right))
    return timestamps, distances


def align_distance(timestamp, timestamps, distances):
    outside = max(timestamps[0] - timestamp, timestamp - timestamps[-1], 0)
    if outside > Decimal(str(MAX_EXTRAPOLATION_S)):
        return None, "unavailable"
    index = min(max(bisect_right(timestamps, timestamp) - 1, 0), len(timestamps) - 2)
    fraction = (timestamp - timestamps[index]) / (timestamps[index + 1] - timestamps[index])
    distance = distances[index] + float(fraction) * (distances[index + 1] - distances[index])
    return distance, "extrapolated" if outside else "interpolated"
