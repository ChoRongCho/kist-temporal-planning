"""Wall-clock and optional fixed-iteration bounds, shared accounting only."""
import math
import time

class Budget:
    def __init__(self, seconds, iterations):
        if not math.isfinite(seconds) or seconds <= 0 or iterations <= 0:
            raise ValueError('Search time and iteration limit must be positive')
        self.started = time.perf_counter()
        self.deadline = self.started + seconds
        self.limit = iterations
        self.used = 0

    def take(self):
        if self.used >= self.limit or time.perf_counter() >= self.deadline:
            return False
        self.used += 1
        return True

    @property
    def elapsed(self):
        return time.perf_counter() - self.started
