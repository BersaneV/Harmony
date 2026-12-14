"""Reduce two private WebRTC reports to an aggregate, shareable comparison."""
import json
import math
import statistics
import sys
from pathlib import Path


def percentile(values, fraction):
    return sorted(values)[math.ceil(len(values) * fraction) - 1]


def queue_replay(intervals, capacity_mbps):
    """Fluid upload queue, constant rate inside each observed interval, 250 ms buffer."""
    rate = capacity_mbps * 1_000_000
    backlog = dropped = sent = peak = 0
    for row in intervals:
        seconds = row["seconds"]
        bits = row["owner_upload_rtp_bps"] * seconds
        sent += bits
        available = max(0, backlog + bits - rate * seconds)
        backlog = min(rate * 0.25, available)
        dropped += available - backlog
        peak = max(peak, backlog)
    return dict(uplink_mbps=capacity_mbps, peak_queue_ms=round(peak * 1000 / rate, 1),
                excess_percent=round(100 * dropped / sent, 3))


def reduce_run(path):
    run = json.loads(path.read_text())
    cost = json.loads(path.with_suffix(".resources.json").read_text())
    if run.get("sources_unchanged") is not True:
        raise ValueError("Missing or failed source integrity check")
    if cost.get("samples", 0) < 1:
        raise ValueError("No process samples")
    if run["status"] not in ("PASS", "FAIL") or (run["status"] == "PASS") != (cost["harness_exit"] == 0):
        raise ValueError("Missing or inconsistent exit status")
    if len(run["cleanup"]) != 8 or len(run["host_cleanup"]) != run["browser_processes"]:
        raise ValueError("Missing cleanup data")
    if run["moderation_status"] != "PASS" or any(
        not row["capture_stopped"] or not row["context_disposed"] for row in run["cleanup"]
    ) or not all(row["profile_removed"] for row in run["host_cleanup"]):
        raise ValueError("Incomplete lifecycle")
    gates = [run["functional_status"], run["quality_status"]]
    if any(g not in ("PASS", "FAIL") for g in gates):
        raise ValueError("Missing gate")
    if (run["status"] == "PASS") != all(g == "PASS" for g in gates):
        raise ValueError("Failure outside the measured gates")
    stable = run["stability"]
    windows = run["intervals"]
    if not windows or not all(w["completed"] for w in windows):
        raise ValueError("Incomplete sampling interval")
    if any(len(w["audio"]) != 63 or len(w["screens"]) != 7 for w in windows):
        raise ValueError("Incomplete media observations")
    fps = [v["average_fps"] for v in stable["viewers"]]
    if len(fps) != 7 or stable["directed_voice_streams"] != 56:
        raise ValueError("Expected one sender and seven viewers")
    rtt = [p["iceRttMs"] for s in run["samples"] for c in s["clients"]
           for p in c["rtp"] if p.get("iceRttMs") is not None]
    upload = [w["owner_upload_rtp_bps"] / 1e6 for w in windows]
    if stable["duration_seconds"] < run["requested"]["seconds"]:
        raise ValueError("Short measurement")
    return dict(status=run["status"], functional=run["functional_status"],
                quality=run["quality_status"], moderation=run["moderation_status"],
                checks=len(run["checks"]),
                duration_s=round(stable["duration_seconds"], 2),
                cap_mbps=run["requested"]["bitrate_per_viewer"] / 1e6,
                fps_range=[round(min(fps), 3), round(max(fps), 3)],
                viewers=[{k: round(v[k], 4) for k in (
                    "receiver", "average_fps", "average_received_fps", "dropped_frames",
                    "final_width", "final_height")} for v in stable["viewers"]],
                median_sender_rtp_mbps=round(statistics.median(upload), 3),
                p95_sender_rtp_mbps=round(percentile(upload, 0.95), 3),
                p95_ice_rtt_ms=round(percentile(rtt, 0.95), 2) if rtt else None,
                frozen_intervals=stable["frozen_intervals"],
                audio_failures=stable["audio_interval_failures"],
                total_audio_checks=sum(len(w["audio"]) for w in windows),
                failed_windows=[round(w["elapsed_seconds"], 2) for w in windows
                                if any(not a["pass"] for a in w["audio"])],
                min_sender_clock_ratio=round(min(c["sender_ratio"] for w in windows
                    for c in w["audio_clock_progress"] if c["sender_ratio"] is not None), 4)
                    if run["media_source"] == "webaudio-canvas" else None,
                final_inbound_loss_counter=sum(
                    row["packetsLost"] for client in run["samples"][-1]["clients"]
                    for peer in client["rtp"] for row in peer["rtp"]
                    if row["direction"] == "inbound" and row.get("packetsLost") is not None
                ),
                dropped_frames=sum(v["dropped_frames"] for v in stable["viewers"]),
                max_concealment_percent=round(100 * stable["max_audio_concealment_ratio"], 3),
                resources={k: round(cost[k], 2) for k in (
                    "samples", "cpu_median", "cpu_peak", "rss_median_mib", "rss_peak_mib")},
                simulated_uplinks=[queue_replay(windows, rate) for rate in (2, 5, 10, 25)]), run


def compare(paths):
    studies = [reduce_run(path) for path in paths]
    if len(studies) != 2 or len({r["cap_mbps"] for r, _ in studies}) != 2:
        raise ValueError("Two distinct bitrate budgets required")
    def identity(run):
        return (run["browser"]["product"], run["media_source"], run["browser_mode"],
                run["audio_graph_mode"], run["video_codec_preference"],
                {k: v for k, v in run["sources"].items() if k.endswith("_sha256")},
                {k: v for k, v in run["requested"].items() if k != "bitrate_per_viewer"})
    if identity(studies[0][1]) != identity(studies[1][1]):
        raise ValueError("Different client, server, browser, source or test settings")
    browser, media, mode, audio_mode, codec, sources, requested = identity(studies[0][1])
    return dict(browser=browser, media=media, mode=mode, audio_mode=audio_mode, codec=codec, sources=sources,
                requested=requested, runs=[row for row, _ in studies])


if __name__ == "__main__":
    # Producing diagnostics is distinct from passing the acceptance gate.
    if len(sys.argv) not in (2, 3):
        raise SystemExit("Pass one completed run or two matched bitrate trials")
    paths = [Path(p) for p in sys.argv[1:]]
    try:
        if len(paths) == 1:
            row, run = reduce_run(paths[0])
            result = dict(browser=run["browser"]["product"], media=run["media_source"],
                          requested=run["requested"], audio_mode=run["audio_graph_mode"],
                          codec=run["video_codec_preference"], runs=[row])
        else:
            result = compare(paths)
    except (KeyError, ValueError, OSError) as problem:
        raise SystemExit(f"Cannot compare: {problem}") from problem
    print(json.dumps(result, indent=2))
    if any(r["status"] != "PASS" for r in result["runs"]):
        raise SystemExit(1)
