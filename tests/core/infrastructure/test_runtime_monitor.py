import subprocess
import sys

from project_auditor.core.infrastructure.runtime_monitor import RuntimeMonitor


def test_monitor_samples_a_running_process():
    proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(5)"])
    try:
        report = RuntimeMonitor(interval_s=0.2).monitor(proc.pid, duration_s=1.0)
    finally:
        proc.terminate()
        proc.wait()

    assert report.pid == proc.pid
    assert len(report.samples) >= 3
    assert all(sample.rss_mb > 0 for sample in report.samples)


def test_monitor_flags_memory_growth_as_leak():
    from project_auditor.core.infrastructure.runtime_monitor import RuntimeMonitor as RM
    from project_auditor.core.infrastructure.runtime_monitor import RuntimeSample

    samples = [
        RuntimeSample(elapsed_s=0.0, cpu_percent=5.0, rss_mb=100.0),
        RuntimeSample(elapsed_s=1.0, cpu_percent=5.0, rss_mb=100.0),
        RuntimeSample(elapsed_s=2.0, cpu_percent=5.0, rss_mb=200.0),
        RuntimeSample(elapsed_s=3.0, cpu_percent=5.0, rss_mb=200.0),
    ]
    issues = RM._detect_issues(1234, samples)
    assert any(i.rule == "runtime:memory-leak" for i in issues)
