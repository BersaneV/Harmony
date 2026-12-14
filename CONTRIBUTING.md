# Contributing to Harmony

For a user-facing problem, start with the [issue checklist](docs/START.md#report-a-reproducible-issue). Use synthetic data and a disposable local instance. Do not test against the pilot or submit private recordings, accounts, logs or signing material.

## Development

Use the [pinned Rust toolchain](rust-toolchain.toml) and the Node version in the [verification workflow](.github/workflows/verify.yml). Run `npm ci` from the root. Start the web development client with `npm run dev` and connect to your own server. See [operations](docs/OPERATIONS.md) for setup and [architecture](ARCHITECTURE.md) for boundaries.

| Change | Checks from the root |
|---|---|
| Client | `npm run typecheck`, `npm test`, `npm run build` |
| Rust | `cargo fmt --all --check`, `cargo clippy --workspace --all-targets --locked -- -D warnings` |
| Capacity reporting | `python3 scripts/test_capacity_profile.py` and the [profile guide](docs/CAPACITY-PROFILES.md) |
| Integration or packaging | Follow the matching jobs in [CI](.github/workflows/verify.yml) with isolated data |

Include the client and server versions, operating system, scope and observed results. For media, separate capture, reception and displayed rates. Include every receiver and retain failed runs. A headless browser test cannot validate physical audio devices. Keep signing and distribution separate from development builds.
