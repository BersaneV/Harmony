# Your first Harmony call

[Windows preview and checksums](https://github.com/BersaneV/Harmony/releases/tag/v0.4.13) · [Guia em português](../README.pt-BR.md)

The published desktop installer targets Windows x64. It needs WebView2, an internet connection to the chosen server and working audio devices for voice. No minimum CPU, RAM or household connection speed has been established. The web client is also available when self-hosting.

1. Download the x64 setup file from the release page. Check the version and checksum against the release assets. Run the installer.
2. Open Harmony. Keep the pilot server or select your own before signing in. Accounts and communities belong to that server.
3. Join via an invitation or create a community and invite a second tester. Send a message in a text channel.
4. Join the same voice channel, then choose the desired microphone and output. Ask the other participant to confirm what they hear.
5. Preview a non-sensitive test window before sharing. Compare the requested frame rate with playback statistics at the receiver.

## Common questions

**Why do I see fewer frames than I requested?** The capture source, encoder, connection and receiving device all affect playback. Record both requested and displayed settings. [Measured limits](CAPACITY-PROFILES.md) vary across versions.

**Why is the community missing?** Confirm both people selected the same server and that the invitation is still valid.

**What if the audio changes when I join?** Check the selected output device and the in-app audio settings. Compare wired and Bluetooth playback before reporting the issue.

**How do I uninstall?** Close the app and remove Harmony from Windows Settings → Apps → Installed apps. This removes the local application. Server-side accounts and messages have a separate lifecycle.

## Report a reproducible issue

Check [existing issues](https://github.com/BersaneV/Harmony/issues). Include the app version, OS, number of participants, steps, expected behaviour and what you observed. For media problems, include the requested profile and measured playback. Redact account details, private conversations, invitation URLs and network identifiers. Do not attach raw diagnostic archives.
