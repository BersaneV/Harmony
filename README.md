# Harmony

An open-source desktop app for communities, voice calls, chat and screen sharing. The Windows client uses Tauri, React and TypeScript. A Rust server handles accounts, messages and signalling. Calls use WebRTC.

[Download Windows x64 preview](https://github.com/BersaneV/Harmony/releases/download/v0.4.13/Harmony_0.4.13_x64-setup.exe) · [Watch the demo](https://bersanev.github.io/projects/harmony/?lang=en) · [First call](docs/START.md) · [Português](README.pt-BR.md)

![A viewer following a shared screen in the Harmony 0.4.2 Windows test](docs/evidence/client-7.png)

## Try the Windows preview

[Version 0.4.13](https://github.com/BersaneV/Harmony/releases/tag/v0.4.13) is a pre-release. Install the x64 client, choose the configured pilot or your own server and create an account. Join a community with an invitation or create your own. Select a voice channel, check your audio devices and preview the window you want to share.

| Feature | What to expect |
|---|---|
| Messaging | Channels, direct messages, attachments, reactions and persistent history |
| Calls | Voice, camera, screen sharing and per-user volume |
| Screen controls | Resolution, frame rate, bitrate, preview and playback statistics |
| Hosting | Self-hosted Rust server, SQLite and local file storage. LiveKit is optional |

The server stores message history. This preview does not offer end-to-end encryption for stored content. Test with non-sensitive material. See the [user guide](docs/START.md) for common questions, removal and issue reporting.

## What the tests cover

| Version | Environment | Scenario | Outcome |
|---|---|---|---|
| [0.4.2](docs/EXE-WAN-0.4.2.md) | Eight Windows VMs | 720p30 | Passed at about 29 displayed FPS |
| [0.4.10](docs/EXE-WAN-0.4.10.md) | Eight Windows VMs | 720p30 | Passed |
| 0.4.10 | Same trial design | 1080p60 | Distinct source frames fell below target |
| 0.4.10 | Same trial design | 1440p60 | Frame rate and freeze targets missed |
| [0.4.13](https://github.com/BersaneV/Harmony/actions/runs/49347332172) | Linux CI, eight clients | Generated media, 720p15 | Passed with 13.53–15.00 displayed FPS across seven viewers |
| 0.4.13 | Windows CI | Build, install and uninstall | Passed separately |

Selecting a resolution does not guarantee the corresponding frame rate. In [macOS capacity tests](docs/CAPACITY-PROFILES.md), the generated-device run passed 391 checks. WebAudio trials in eight separate processes failed the audio threshold at both tested bitrate caps. Physical headsets, home networks and 5G still need separate validation.

[Windows measurements](docs/evidence/exe-wan-0.4.2-20261115.png) · [Test methodology](docs/VALIDATION.md) · [Known limits](ROADMAP.md)

## How it works

```mermaid
flowchart LR
 A[Client A] <-->|HTTPS and signalling| S[Rust server]
 S --> DB[(SQLite)]
 S --> Files[Local files]
 S <-->|HTTPS and signalling| B[Client B]
 A <-->|Peer media| B
 A -.->|Optional relay| SFU[LiveKit]
 SFU -.-> B
```

A full mesh of eight clients creates 28 peer connections. A relay changes the screen transport path and the sender's upload budget. See [P2P calls](docs/P2P-CALLS.md) and the [architecture record](ARCHITECTURE.md).

## Self-host or contribute

For a dedicated Linux host with Docker Engine, Compose and Python 3, run the following in a fresh checkout.

```sh
python3 scripts/configure.py
docker compose up -d --build
```

The generator creates private local settings. Keep them out of Git. The API and web client are available on [loopback](http://127.0.0.1:8080). Read [operations](docs/OPERATIONS.md) before configuring a public host.

[Development and contribution](CONTRIBUTING.md) · [Release history](CHANGELOG.md) · [API](docs/API.md) · [Desktop client](apps/desktop/README.md)

## License

[Apache-2.0](LICENSE) applies to the original code. Dependencies retain their [own licenses](docs/dependency-licenses.json).
