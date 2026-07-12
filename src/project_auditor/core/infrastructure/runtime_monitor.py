from __future__ import annotations

import time
from dataclasses import dataclass

import psutil

from project_auditor.core.domain.models import Issue, Severity

# ponytail: flat thresholds, not adaptive baselines — good enough to catch
# obvious leaks/CPU hogs during a short manual audit run; tune per-project if noisy.
_LEAK_GROWTH_THRESHOLD = 0.20
_THREAD_LEAK_GROWTH_THRESHOLD = 0.20
_HIGH_CPU_THRESHOLD = 90.0


@dataclass(frozen=True)
class RuntimeSample:
    elapsed_s: float
    cpu_percent: float
    rss_mb: float
    threads: int


@dataclass(frozen=True)
class RuntimeReport:
    pid: int
    samples: tuple[RuntimeSample, ...]
    issues: tuple[Issue, ...]


class RuntimeMonitor:
    """Samples CPU, RSS memory and thread count of a running process over a fixed window."""

    def __init__(self, interval_s: float = 0.5) -> None:
        self._interval_s = interval_s

    def monitor(self, pid: int, duration_s: float = 10.0) -> RuntimeReport:
        process = psutil.Process(pid)
        process.cpu_percent(interval=None)  # prime the internal counter

        samples: list[RuntimeSample] = []
        start = time.monotonic()
        while time.monotonic() - start < duration_s:
            time.sleep(self._interval_s)
            elapsed = time.monotonic() - start
            try:
                cpu = process.cpu_percent(interval=None)
                rss_mb = process.memory_info().rss / (1024 * 1024)
                threads = process.num_threads()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                issues = self._detect_issues(pid, samples) + (self._crash_issue(pid, elapsed),)
                return RuntimeReport(pid=pid, samples=tuple(samples), issues=issues)
            samples.append(RuntimeSample(elapsed_s=elapsed, cpu_percent=cpu, rss_mb=rss_mb, threads=threads))

        issues = self._detect_issues(pid, samples)
        return RuntimeReport(pid=pid, samples=tuple(samples), issues=issues)

    @staticmethod
    def _crash_issue(pid: int, elapsed_s: float) -> Issue:
        return Issue(
            rule="runtime:crash",
            severity=Severity.HIGH,
            message=f"Process exited after {elapsed_s:.1f}s, before the monitoring window completed",
            file=f"pid:{pid}",
        )

    @staticmethod
    def _growth(values: list[float]) -> tuple[float, float, float]:
        """Returns (ratio, first_half_avg, second_half_avg) for a series split in half."""
        midpoint = len(values) // 2
        first_half_avg = sum(values[:midpoint]) / midpoint
        second_half = values[midpoint:]
        second_half_avg = sum(second_half) / len(second_half)
        ratio = (second_half_avg - first_half_avg) / first_half_avg if first_half_avg > 0 else 0.0
        return ratio, first_half_avg, second_half_avg

    @classmethod
    def _detect_issues(cls, pid: int, samples: list[RuntimeSample]) -> tuple[Issue, ...]:
        if len(samples) < 2:
            return ()

        issues: list[Issue] = []

        rss_ratio, rss_first, rss_second = cls._growth([s.rss_mb for s in samples])
        if rss_ratio > _LEAK_GROWTH_THRESHOLD:
            issues.append(
                Issue(
                    rule="runtime:memory-leak",
                    severity=Severity.HIGH,
                    message=(
                        f"RSS memory grew {rss_ratio:.0%} during the monitoring window "
                        f"({rss_first:.1f}MB -> {rss_second:.1f}MB) — possible memory leak"
                    ),
                    file=f"pid:{pid}",
                )
            )

        thread_ratio, thread_first, thread_second = cls._growth([float(s.threads) for s in samples])
        if thread_ratio > _THREAD_LEAK_GROWTH_THRESHOLD:
            issues.append(
                Issue(
                    rule="runtime:thread-leak",
                    severity=Severity.HIGH,
                    message=(
                        f"Thread count grew {thread_ratio:.0%} during the monitoring window "
                        f"({thread_first:.0f} -> {thread_second:.0f}) — possible thread leak"
                    ),
                    file=f"pid:{pid}",
                )
            )

        avg_cpu = sum(s.cpu_percent for s in samples) / len(samples)
        if avg_cpu > _HIGH_CPU_THRESHOLD:
            issues.append(
                Issue(
                    rule="runtime:high-cpu",
                    severity=Severity.MEDIUM,
                    message=f"Sustained high CPU usage: {avg_cpu:.0f}% average over the monitoring window",
                    file=f"pid:{pid}",
                )
            )

        return tuple(issues)
