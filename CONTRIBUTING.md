# Contributing to Docqora

Thanks for your interest in Docqora. Bug reports, ideas, docs fixes and code are all welcome.

## Where to start

- Issues labelled [`good first issue`](https://github.com/TeamRyvont/Docqora/labels/good%20first%20issue)
  are small and self-contained. [`help wanted`](https://github.com/TeamRyvont/Docqora/labels/help%20wanted)
  issues are larger pieces we would like help with.
- Comment on an issue before you start, so two people don't do the same work.
- For a bigger change, open an issue first and describe the plan.
- A `.docx` file that opens or lays out wrongly is one of the most useful bug reports you can send.
  Attach it only if it contains nothing private.

## Build and run

Install [Rust](https://rustup.rs), then:

```sh
git clone https://github.com/TeamRyvont/Docqora.git
cd Docqora
cargo run --release -p docqora
```

The first build takes a while. The app lives in `apps/docqora`, the command line in `apps/docqora-cli`,
and the engine in `crates/` (layout, docx, pdf, render and others).

## Before you open a pull request

```sh
cargo fmt --all
cargo clippy -p <crates you touched> --all-targets -- -D warnings
cargo test --locked -p <crates you touched>
```

- Keep each pull request to one change, with a title that says what changed in plain English.
- Don't add secrets, personal data or machine-specific paths.

## License

By contributing, you agree that your contributions are licensed under MIT OR Apache-2.0,
the same terms as the project ([LICENSE-MIT](LICENSE-MIT), [LICENSE-APACHE](LICENSE-APACHE)).
