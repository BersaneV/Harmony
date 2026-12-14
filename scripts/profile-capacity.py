"""Profile the stock local eight-client harness and its child processes on macOS/Linux."""
import json
import os
from pathlib import Path
import statistics
import subprocess
import time
from urllib.parse import urlparse


def descendants(rows, root):
    children = {root}
    while True:
        current = children | {pid for pid, parent, _, _ in rows if parent in children}
        if current == children:
            return [row for row in rows if row[0] in children]
        children = current


def sample(root):
    ps = subprocess.check_output(
        ["ps", "-axo", "pid=,ppid=,pcpu=,rss="], text=True,
        env={**os.environ, "LC_ALL": "C"})
    rows = []
    for line in ps.splitlines():
        pid, parent, cpu, rss = line.split()
        rows.append((int(pid), int(parent), float(cpu), int(rss)))
    group = descendants(rows, root)
    if not any(row[0] == root for row in group):
        return None
    return [round(sum(row[2] for row in group), 1),
            round(sum(row[3] for row in group) / 1024, 1)]


def main():
    for name in ("HARMONY_TEST_URL", "HARMONY_WEB_URL"):
        if urlparse(os.environ[name]).hostname not in {"localhost", "127.0.0.1", "::1"}:
            raise SystemExit("Use a disposable loopback fixture")
    output = Path(os.environ["HARMONY_CALL_REPORT"])
    if output.exists():
        raise SystemExit("Use a fresh report path")
    output.parent.mkdir(exist_ok=True, parents=True)
    samples = []
    started = time.monotonic()
    with subprocess.Popen(["node", "scripts/test_call_capacity.mjs"]) as child:
        try:
            while child.poll() is None:
                point = sample(child.pid)
                if point and child.poll() is None:
                    samples.append(point)
                try:
                    child.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    pass
        finally:
            if child.poll() is None:
                child.terminate()
    if not samples:
        raise SystemExit("No samples")
    cpu, rss = zip(*samples)
    result = dict(seconds=round(time.monotonic()-started, 1), samples=len(cpu),
                  harness_exit=child.returncode, cpu_median=statistics.median(cpu),
                  cpu_peak=max(cpu), rss_median_mib=statistics.median(rss), rss_peak_mib=max(rss))
    output.with_suffix(".resources.json").write_text(json.dumps(result, indent=2)+"\n")
    raise SystemExit(child.returncode)


if __name__ == "__main__":
    main()
