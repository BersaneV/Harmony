# Harmony

[60-second walkthrough](docs/harmony-demo.mp4) · [CPU, memory and media profiles](docs/CAPACITY-PROFILES.md)

| Sender | Viewer |
|---|---|
| ![Harmony 0.4.2 · VM 1](docs/evidence/client-0.png) | ![Harmony 0.4.2 · VM 8](docs/evidence/client-7.png) |

[Harmony 0.4.2 · WebRTC · 8 VMs · 720p](docs/EXE-WAN-0.4.2.md) · [Screen relay tests](apps/desktop/src/lib/screen-relay.test.ts)

[Português](README.md) · [Windows preview](https://github.com/BersaneV/Harmony/releases/tag/v0.4.13) · [Self-hosting](docs/OPERATIONS.md)

A community chat and calling app with a Tauri 2 desktop client, React, TypeScript, a Rust server and SQLite. Use text channels, direct messages, voice, video and screen sharing. The server handles membership, permissions, message history and signalling. WebRTC carries peer media. LiveKit is optional.

```mermaid
flowchart LR
 A[Desktop A] <-->|Messages and signalling| S[Rust server]
 S <--> D[(SQLite)]
 S <-->|Messages and signalling| B[Desktop B]
 A <-->|WebRTC peer media| B
```

## A measured limit

[Eight Windows VMs on version 0.4.2](docs/EXE-WAN-0.4.2.md) sustained voice on all clients. Seven viewers received a 720p share at 28.96–28.98 displayed FPS with no counted freezes during the sustained interval. The requested rate was 30 FPS. [Subsequent 1080p60 and 1440p60 trials](docs/EXE-WAN-HIGHRES.md) missed their frame-rate targets. These trials do not validate home networks or capture on physical Windows hardware.

![Pairwise latency and measured screen frame rates](docs/evidence/exe-wan-0.4.2-20261115.png)

## Run your own instance

On a dedicated Linux server with Docker Engine, Compose and Python 3, run `python3 scripts/configure.py` then `docker compose up -d --build`. Open http://127.0.0.1:8080 locally. Keep the generated environment file private. Read the [validation notes](docs/VALIDATION.md) and [media design](docs/P2P-CALLS.md) before deployment. The server stores persistent messages. This release does not promise end-to-end encryption for stored content.
