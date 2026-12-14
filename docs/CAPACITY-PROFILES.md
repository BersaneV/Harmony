# Harmony 0.4.13 · capacity experiments

[One-minute visual walkthrough](harmony-demo.mp4) · [Three Windows profiles](EXE-WAN-0.4.10.md) · [Raw aggregate for the local generated-device trial](evidence/capacity-native-macos.json)

## Scope

The walkthrough uses stills from version 0.4.2 and measurements from version 0.4.10. The experiments below use client source from 63753a6, a locally compiled Rust debug server and isolated Chrome processes on one Mac. Media comes from the test fixtures. A successful browser run does not certify a physical Windows device, the Tauri capture bridge, acoustic echo cancellation, a residential connection or a mobile network. No customer content or actual microphone recording is involved.

In the separate three-client check, 54 assertions passed. The receiver decoded two changing colours from an owned browser tab. The call stayed connected for 125 seconds and explicit re-entry rebuilt the mesh. This scenario used a pre-existing local debug server. The eight-client runs below used a fresh locked build. The automated checks cover the declared scenarios only.

## Eight clients, generated devices

At 720p15 with a 4 Mb/s screen cap per viewer, a 30-second startup window preceded 181.64 seconds of measurement. The generated WAV/Y4M fixture passed 391 assertions. Seven viewers averaged 14.991–14.997 displayed FPS. There were three dropped frames, no frozen intervals and no failed audio interval checks among 3,780 measurements. The owner microphone and screen audio share a generated tone in this fixture. Use the separate WebAudio fixture to distinguish content.

The browser harness process tree had a median sampled CPU of 208.6% and median summed resident size of 8,184 MiB. Here 100% corresponds to one logical CPU. This includes eight Chrome processes, their attached helpers and Node, including setup and teardown. It excludes the separately launched API, Vite and any detached helpers. Summed RSS can double-count shared pages. These figures do not represent consumption by one desktop app.

## Why track both frame counters?

[An earlier Linux CI run](https://github.com/BersaneV/Harmony/actions/runs/49339170352) failed its quality gate. Viewer 7 recorded 15.0039 total FPS and 11.969 displayed FPS with 551 dropped frames. The latter missed the 12 FPS minimum. The received counter is the HTML video element's total frame count, not a direct packet count. Neither the counters nor the passing local run identify the root cause. The report now emits per-viewer margins and the difference between rates. It checks unrounded values and retains the original thresholds.

## Reproduction

Use a clean checkout with the pinned Rust toolchain, Python 3, Node 24 or 26, Chrome and ports 1420 and 18581 free. Use a disposable local environment with no other Harmony settings exported. On Linux set HARMONY_CHROME to the installed browser path. The native run uses generated media with the same restrictions described in the harness. Run each separately to avoid competing workloads.

```bash
npm ci
cargo build --locked -p harmony-server --bin harmony-server
python3 scripts/test_capacity_profile.py
bash scripts/run-capacity-profile.sh native
bash scripts/run-capacity-profile.sh 4
bash scripts/run-capacity-profile.sh 1
```

The launcher prints a private directory for each run. Keep the full reports, databases, configuration and browser logs private. Run the following with the actual printed paths.

```bash
python3 scripts/compare-capacity.py "$NATIVE/run.json"
python3 scripts/compare-capacity.py "$LOW/run.json" "$HIGH/run.json"
```

The comparison rejects missing source checks, incomplete lifecycles, mismatched inputs and missing resource samples. A completed failed quality or audio gate stays failed and the command exits nonzero even when it emits diagnostic JSON. Use the original process exit and all three gate results.

## Network replay

Each 3-second interval contributes the measured primary outbound RTP bytes. A deterministic queue replays the interval-average rate against 2, 5, 10 and 25 Mb/s uplinks, with a 250 ms buffer. Excess is the fraction of offered bits above this model's capacity and buffer. This does not measure real packet loss. It excludes transport overhead, short bursts, congestion feedback, retransmissions and changes in encoder behaviour. The 1 and 4 Mb/s limits govern each screen sender separately, not the aggregate network link.

## WebAudio diagnostics and negative results

[First complete low-budget trial](evidence/capacity-webaudio-first-macos.json). With generated WebAudio tones and canvas frames, the 1 Mb/s-per-viewer run had 96 failures among 2,520 audio checks across three windows. The highest concealment fraction was 8.431%, above the 2% gate. The minimum sender audio-clock advance divided by wall time was 0.9203. In one window all 63 audio streams missed the criterion. The final inbound RTP packet-loss counters summed to zero. The numbers are consistent with timing pressure on a shared host but do not prove the cause. The counter is an endpoint measurement, not an independent trace.

Discarded trials are excluded from performance comparisons. One 4 Mb/s run overlapped an edit to the test source, and another stopped before the full lifecycle checks completed. Their video subchecks cannot establish an overall pass. An isolated API port mismatch also invalidated the first three-client trial. The repeat used the browser origin configured by the test instance.

## Matched encoder budgets

[Aggregate comparison](evidence/capacity-webaudio-macos.json). The same engine, harness, Chromium version, server and settings ran sequentially with generated WebAudio and canvas. No explicit host load control was applied. The rows below report the 120-second trials after a 30-second startup. The separate native fixture above is not a third arm of this comparison.

| Cap per viewer | Gate | Displayed FPS range | Frozen intervals | Failed audio checks | Sender RTP p95 | Median CPU | Peak summed RSS |
|---|---|---|---|---|---|---|---|
| 1 Mb/s | FAIL | 14.696–14.696 | 0 | 44/2520 | 2.291 Mb/s | 204.65% | 10357.3 MiB |
| 4 Mb/s | FAIL | 14.693–14.700 | 0 | 7/2520 | 2.312 Mb/s | 207.1% | 9918.9 MiB |

The measured aggregate upload is below the sum of seven nominal encoder ceilings. A higher ceiling does not force the source to use more bits. These trials do not establish that changing the ceiling causes or prevents audio glitches.

| Simulated uplink | Excess at 1 Mb/s per viewer | Excess at 4 Mb/s per viewer |
|---|---|---|
| 2 Mb/s | 11.195% | 11.959% |
| 5 Mb/s | 0.0% | 0.0% |
| 10 Mb/s | 0.0% | 0.0% |
| 25 Mb/s | 0.0% | 0.0% |

Values in this last table are a queue model only. They are not measured WAN loss. The Windows evidence includes separate measurements for 720p, 1080p and 1440p.

### Control for the sender clock

Repeat both WebAudio trials with `HARMONY_CAPACITY_AUDIO_MODE=split` before each launcher command to isolate the generated-source context from the analysis context. Run pairs separately. The comparison tool rejects pairs with mismatched audio graphs or codec preferences. Comparing the two separate summaries is a diagnostic, not a controlled proof of a device issue.
