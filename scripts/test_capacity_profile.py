from pathlib import Path
import runpy
import unittest
from unittest.mock import patch
import json
import tempfile
import subprocess
import sys

here = Path(__file__).parent
profile = runpy.run_path(str(here / "profile-capacity.py"))
compare = runpy.run_path(str(here / "compare-capacity.py"))


class CapacityProfileTests(unittest.TestCase):
    def test_excludes_unrelated_processes_and_counts_nested_helpers(self):
        rows = [(4, 2, 30, 100), (1, 0, 20, 200), (2, 1, 10, 300), (9, 8, 70, 200)]
        self.assertEqual(profile["descendants"](rows, 1), rows[:3])

    def test_uplink_with_spare_capacity_does_not_queue(self):
        rows = [{"seconds": 1, "owner_upload_rtp_bps": 1_000_000}]
        result = compare["queue_replay"](rows, 2)
        self.assertEqual(result["peak_queue_ms"], 0)
        self.assertEqual(result["excess_percent"], 0)

    def test_buffer_caps_excess_and_drains(self):
        rows = [{"seconds": 1, "owner_upload_rtp_bps": b} for b in [2_000_000, 0, 1_250_000]]
        result = compare["queue_replay"](rows, 1)
        self.assertEqual(result["peak_queue_ms"], 250)
        self.assertAlmostEqual(result["excess_percent"], 23.077)

    def test_missing_or_changed_source_is_not_publishable(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "run.json"
            path.with_suffix(".resources.json").write_text("{}")
            for payload in ({}, {"sources_unchanged": False}):
                path.write_text(json.dumps(payload))
                with self.assertRaisesRegex(ValueError, "integrity"):
                    compare["reduce_run"](path)

    def test_different_engines_are_not_compared(self):
        def experiment(cap, digest):
            return ({"cap_mbps": cap}, {"browser": {"product": "Chrome"},
                    "media_source": "canvas", "browser_mode": "processes",
                    "audio_graph_mode": "shared", "video_codec_preference": "default",
                    "sources": {"engine_sha256": digest},
                    "requested": {"bitrate_per_viewer": cap * 1000000}})
        with patch.dict(compare["compare"].__globals__, {
            "reduce_run": lambda i: experiment(i, str(i))
        }):
            with self.assertRaisesRegex(ValueError, "Different client"):
                compare["compare"]([1, 4])

    def test_audio_and_codec_must_match(self):
        for setting in ("audio_graph_mode", "video_codec_preference"):
            def sample(cap):
                run = {"browser": {"product": "Chrome"}, "media_source": "canvas",
                       "browser_mode": "processes", "audio_graph_mode": "shared",
                       "video_codec_preference": "default", "sources": {"engine_sha256": "abc"},
                       "requested": {"bitrate_per_viewer": cap * 1000000}}
                if cap == 4:
                    run[setting] = "different"
                return {"cap_mbps": cap}, run

            with patch.dict(compare["compare"].__globals__, {"reduce_run": sample}):
                with self.assertRaisesRegex(ValueError, "Different client"):
                    compare["compare"]([1, 4])

    def test_display_margin_uses_unrounded_values_without_logging_raw_peers(self):
        report = {
            "requested": {"minimum_average_fps": 12, "width": 1280, "height": 720},
            "stability": {"viewers": [{"receiver": 7, "average_received_fps": 15.0039,
                                      "average_fps": 11.96899, "internal": "private-fixture"}]},
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "run.json"
            path.write_text(json.dumps(report))
            output = subprocess.check_output(
                [sys.executable, str(here / "report_call_capacity.py"), str(path)], text=True)
            self.assertNotIn("private-fixture", output)
            rows = [json.loads(line) for line in output.splitlines()]
            margin = next(row for row in rows if row["kind"] == "display_margin")
            self.assertFalse(margin["met_display_threshold"])
            self.assertAlmostEqual(margin["display_margin_fps"], -0.031)

    def test_nearest_rank(self):
        self.assertEqual(compare["percentile"](range(1, 21), .95), 19)


if __name__ == "__main__":
    unittest.main()
