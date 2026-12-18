<!-- agents-md-pack template v2026.12. Score and update it: https://jains99.github.io/agents-md-pack/ Keep this line to learn about newer versions; it contains no tracking. -->
# AGENTS.md

Scope: whole repository. This is a Cargo workspace; every crate lives under `crates/` and shares one `Cargo.lock`.

## Project

Rust workspace for a payments API. `payments-core` holds domain types and money math, `payments-api` is the HTTP binary that depends on it. Rust stable, edition 2021. Clippy and rustfmt are enforced, and tests run with plain `cargo test` (nextest is fine too when installed).

## Setup

```bash
rustup toolchain install stable
rustup component add clippy rustfmt
cargo build --workspace
cargo run -p payments-api
```

## Commands

```bash
cargo build --workspace                                   # build every crate
cargo test --workspace                                    # full test suite
cargo test -p payments-core checked_add_rejects_overflow  # one test by name
cargo clippy --workspace --all-targets -- -D warnings      # lint, warnings are errors
cargo fmt --all --check                                    # fails if unformatted
cargo fmt --all                                           # apply formatting
cargo run -p payments-api                                 # run the API binary
```

## Layout

- `crates/core/` the `payments-core` library: domain types, no IO, no HTTP.
- `crates/api/` the `payments-api` binary: routing, handlers, wiring.
- `Cargo.toml` workspace members, shared dependencies and lint levels.
- `Cargo.lock` committed; never delete it or regenerate it by hand.
- `target/` build output, gitignored, never committed.

## Patterns

- Dependencies are declared once in `[workspace.dependencies]` and referenced with `dep.workspace = true`.
- Workspace lint levels live in `[workspace.lints]`. Do not lower a lint locally without a comment explaining why.
- Money is `i64` minor units. Never use floats for amounts.
- Library functions return `Result` or `Option`; `unwrap` and `expect` are denied by clippy outside tests.
- Errors use `thiserror` in the library and `anyhow` only at the binary boundary.
- No `unsafe`. The workspace denies it; a rare justified exception carries `#[allow(unsafe_code)]`, a `// SAFETY:` comment saying why it is sound, and a test.

## Testing

- Unit tests live next to the code in `#[cfg(test)] mod tests`. Integration tests go in `crates/<crate>/tests/`.
- Run `cargo test --workspace` before reporting done; one test runs with `cargo test -p <crate> <test_name>`.
- A bug fix needs a regression test that fails before the fix.
- Tests must not hit the network or the real clock; inject both.

## Boundaries

- Never commit `target/` or any build artifact.
- Never add `unsafe` code without `#[allow(unsafe_code)]`, a `// SAFETY:` comment and a test.
- Never edit `Cargo.lock` by hand; change `Cargo.toml` and let cargo update it.
- Do not add a dependency for what `std` already provides.
- Do not change the workspace `edition` or the MSRV without asking.
- Never leave `dbg!`, `todo!` or `println!` debugging in library code.

## Code Review Rules

- No `unsafe` is added without `#[allow(unsafe_code)]`, a `// SAFETY:` comment and a test that exercises the invariant.
- Money stays `i64` minor units; a float is never used for an amount.
- A shared dependency is declared once in `[workspace.dependencies]` and referenced with `dep.workspace = true`.

## Done means

1. `cargo fmt --all --check` passes.
2. `cargo clippy --workspace --all-targets -- -D warnings` passes.
3. `cargo test --workspace` passes.
4. New behavior has a test and the crate root docs are updated.
