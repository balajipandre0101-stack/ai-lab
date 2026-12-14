"""Circuit breaker protection for the AI service."""

import threading
from time import monotonic


class CircuitBreakerOpen(Exception):
    """Raised when the circuit breaker blocks a request."""


class CircuitBreaker:
    """Prevent repeated calls when the AI service is failing."""

    def __init__(
        self,
        failure_threshold: int = 3,
        recovery_timeout: float = 30.0,
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout

        self.failure_count = 0
        self.last_failure_time = 0.0
        self.is_open = False
        self.probe_in_progress = False

        self.lock = threading.Lock()

    def before_request(self) -> None:
        """Check whether a request is allowed."""
        with self.lock:
            if not self.is_open:
                return

            elapsed = monotonic() - self.last_failure_time

            if elapsed < self.recovery_timeout:
                raise CircuitBreakerOpen("AI service circuit is open. Try again later.")

            if self.probe_in_progress:
                raise CircuitBreakerOpen(
                    "AI service recovery check is already running."
                )

            self.probe_in_progress = True

    def record_success(self) -> None:
        """Reset the circuit after a successful request."""
        with self.lock:
            self.failure_count = 0
            self.is_open = False
            self.probe_in_progress = False

    def record_failure(self) -> None:
        """Count failures and open the circuit when the threshold is reached."""
        with self.lock:
            self.failure_count += 1
            self.last_failure_time = monotonic()
            self.probe_in_progress = False

            if self.failure_count >= self.failure_threshold:
                self.is_open = True
