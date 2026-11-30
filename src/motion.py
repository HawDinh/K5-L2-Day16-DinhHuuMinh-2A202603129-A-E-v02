"""Read KITTI OXTS with the sensor's original nanosecond timestamps."""

from bisect import bisect_left, bisect_right
from datetime import datetime
from itertools import pairwise
from math import asin, cos, hypot, radians, sin, sqrt


NS = 1_000_000_000


def timestamps_ns(archive, path):
    result = []
    for line in archive.read(path).decode("ascii").splitlines():
        whole, _, fraction = line.partition(".")
        elapsed = datetime.fromisoformat(whole) - datetime(1970, 1, 1)
        result.append((elapsed.days * 86400 + elapsed.seconds) * NS + int(fraction.ljust(9, "0")))
    return result


def distance_m(left, right):
    lat1, lon1 = map(radians, left)
    lat2, lon2 = map(radians, right)
    haversine = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * 6_371_000 * asin(sqrt(min(haversine, 1.0)))


class Motion:
    def __init__(self, timestamps, speeds, distances):
        self.timestamps = timestamps
        self.speeds = speeds
        self.distances = distances

    @classmethod
    def from_archive(cls, archive, drive_path):
        timestamps = timestamps_ns(archive, f"{drive_path}/oxts/timestamps.txt")
        readings = {}
        for index, time in enumerate(timestamps):
            fields = archive.read(f"{drive_path}/oxts/data/{index:010d}.txt").split()
            value = (tuple(map(float, fields[:2])), hypot(float(fields[8]), float(fields[9])))
            if readings.setdefault(time, value) != value:
                raise ValueError(f"Conflicting OXTS measurements at {time}")
        times = sorted(readings)
        if len(times) < 2:
            raise ValueError("At least two OXTS measurements are required")
        distances = [0.0]
        for left, right in pairwise(times):
            distances.append(distances[-1] + distance_m(readings[left][0], readings[right][0]))
        return cls(times, [readings[t][1] for t in times], distances)

    def nearest(self, timestamp):
        after = bisect_left(self.timestamps, timestamp)
        candidates = range(max(0, after - 1), min(len(self.timestamps), after + 1))
        return min(candidates, key=lambda i: (abs(self.timestamps[i] - timestamp), i))

    def interval(self, start, end, tolerance_ns):
        first = self.nearest(start)
        last = self.nearest(end)
        if max(abs(self.timestamps[first] - start), abs(self.timestamps[last] - end)) > tolerance_ns:
            return None
        lo = min(first, bisect_left(self.timestamps, start))
        hi = max(last + 1, bisect_right(self.timestamps, end))
        if any(b - a > tolerance_ns for a, b in pairwise(self.timestamps[lo:hi])):
            return None
        return max(self.speeds[lo:hi]), self.distances[last] - self.distances[first]
