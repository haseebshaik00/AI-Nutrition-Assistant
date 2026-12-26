from functools import wraps
from threading import Lock
from time import monotonic


class CircuitOpenError(RuntimeError):
    pass


class CircuitBreaker:
    def __init__(self, errors, threshold=3, cooldown=60,
                 clock=monotonic):
        self.errors = errors
        self.threshold = threshold
        self.cooldown = cooldown

        self._clock, self._lock = clock, Lock()
        self._failures, self._generation = 0, 0
        self._opened_at, self._probe = None, False

    def protect(self, fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            with self._lock:
                if self._opened_at is not None:
                    if (self._probe or self._clock() -
                            self._opened_at < self.cooldown):
                        raise CircuitOpenError("Circuit is open")

                    self._probe = True

                generation = self._generation

            try:
                result = fn(*args, **kwargs)

            except self.errors:
                self._record(generation, True)
                raise

            except BaseException:
                self._record(generation, None)
                raise

            self._record(generation, False)
            return result

        return wrapped

    def _record(self, generation, failed):
        with self._lock:
            if generation != self._generation:
                return

            if self._opened_at is not None:
                self._probe = False
                self._generation += 1

                if failed is False:
                    self._opened_at, self._failures = None, 0
                else:
                    self._opened_at = self._clock()

            elif failed is not None:
                self._failures = self._failures + 1 if failed else 0

                if self._failures >= self.threshold:
                    self._opened_at = self._clock()
                    self._generation += 1