from __future__ import annotations

import time
from dataclasses import dataclass

import psutil

from project_auditor.core.domain.models import Issue, Severity

# ponytail: flat thresholds, not adaptive baselines — good enough to catch
# obvious leaks/CPU hogs during a short manual audit run; tune per-project if noisy.
_LEAK_GROWTH_THRESHOLD = 0.20
_HIGH_CPU_THRESHOLD = 90.0


@dataclass(frozen=True)
class RuntimeSample:
    elapsed_s: float
    cpu_percent: float
    rss_mb: float


@dataclass(frozen=True)
class RuntimeReport:
    pid: int
    samples: tuple[RuntimeSample, ...]
    issues: tuple[Issue, ...]


class RuntimeMonitor:
    """Samples CPU and RSS memory of a running process over a fixed window."""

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
            cpu = process.cpu_percent(interval=None)
            rss_mb = process.memory_info().rss / (1024 * 1024)
            samples.append(RuntimeSample(elapsed_s=elapsed, cpu_percent=cpu, rss_mb=rss_mb))

        issues = self._detect_issues(pid, samples)
        return RuntimeReport(pid=pid, samples=tuple(samples), issues=issues)

    @staticmethod
    def _detect_issues(pid: int, samples: list[RuntimeSample]) -> tuple[Issue, ...]:
        if len(samples) < 2:
            return ()

        issues: list[Issue] = []

        midpoint = len(samples) // 2
        first_half_avg = sum(s.rss_mb for s in samples[:midpoint]) / midpoint
        second_half = samples[midpoint:]
        second_half_avg = sum(s.rss_mb for s in second_half) / len(second_half)
        if first_half_avg > 0 and (second_half_avg - first_half_avg) / first_half_avg > _LEAK_GROWTH_THRESHOLD:
            issues.append(
                Issue(
                    rule="runtime:memory-leak",
                    severity=Severity.HIGH,
                    message=(
                        f"RSS memory grew {((second_half_avg - first_half_avg) / first_half_avg):.0%} "
                        f"during the monitoring window ({first_half_avg:.1f}MB -> {second_half_avg:.1f}MB) "
                        f"— possible memory leak"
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
