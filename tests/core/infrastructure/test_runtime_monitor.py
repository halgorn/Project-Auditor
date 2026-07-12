import subprocess
import sys
import threading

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
        RuntimeSample(elapsed_s=0.0, cpu_percent=5.0, rss_mb=100.0, threads=4),
        RuntimeSample(elapsed_s=1.0, cpu_percent=5.0, rss_mb=100.0, threads=4),
        RuntimeSample(elapsed_s=2.0, cpu_percent=5.0, rss_mb=200.0, threads=4),
        RuntimeSample(elapsed_s=3.0, cpu_percent=5.0, rss_mb=200.0, threads=4),
    ]
    issues = RM._detect_issues(1234, samples)
    assert any(i.rule == "runtime:memory-leak" for i in issues)


def test_monitor_flags_thread_growth_as_leak():
    from project_auditor.core.infrastructure.runtime_monitor import RuntimeMonitor as RM
    from project_auditor.core.infrastructure.runtime_monitor import RuntimeSample

    samples = [
        RuntimeSample(elapsed_s=0.0, cpu_percent=5.0, rss_mb=100.0, threads=4),
        RuntimeSample(elapsed_s=1.0, cpu_percent=5.0, rss_mb=100.0, threads=4),
        RuntimeSample(elapsed_s=2.0, cpu_percent=5.0, rss_mb=100.0, threads=10),
        RuntimeSample(elapsed_s=3.0, cpu_percent=5.0, rss_mb=100.0, threads=10),
    ]
    issues = RM._detect_issues(1234, samples)
    assert any(i.rule == "runtime:thread-leak" for i in issues)


def test_monitor_flags_crash_when_process_exits_early():
    proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(0.3)"])
    # reap promptly on exit — psutil reports a dead-but-unreaped child as a
    # zombie with valid (zeroed) stats rather than raising NoSuchProcess
    threading.Thread(target=proc.wait, daemon=True).start()

    report = RuntimeMonitor(interval_s=0.1).monitor(proc.pid, duration_s=3.0)

    assert any(i.rule == "runtime:crash" for i in report.issues)
