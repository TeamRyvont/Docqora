<p align="center"><img src="assets/app-icon/hicolor/256x256/apps/com.ryvont.docqora.png" width="120" alt="Docqora icon: a white letter D shaped like a page, with an amber fold, on a teal tile"></p>

<h1 align="center">Docqora</h1>

<p align="center">A fast, native word processor for Windows, macOS and Linux. Published by <b>Ryvont</b>.</p>

![Docqora being used: typing a document, adding a chart, going through the tabs and switching to the dark theme](docs/images/demo.gif)

[Watch the demo video (MP4)](docs/images/demo.mp4)

| Light | Dark |
|---|---|
| ![The editor in the light theme with a document and a chart](docs/images/editor.png) | ![The same document in the dark theme](docs/images/dark.png) |
| ![An empty document in the light theme](docs/images/start.png) | ![The File page with templates](docs/images/file-page.png) |

## What it does

- Opens and saves `.docx`, `.odt`, `.rtf`, `.html`, `.md`, `.tex` and `.txt`; opens old `.doc` files; exports PDF.
- Ribbon, styles, tables, pictures, charts, equations, headers and footers, footnotes, citations and mail merge.
- Track changes, comments, spelling and grammar, all offline.
- Light and dark themes, and an interface in many languages.
- `docqora-cli` converts documents from the command line.

## Download

Get the latest files from [Releases](https://github.com/TeamRyvont/Docqora/releases).

| System | File |
|---|---|
| Windows 10/11 (x64) | `docqora-<version>-windows-x64-portable.zip`: unzip and run `docqora.exe` |
| macOS (Apple silicon) | `docqora-<version>-macos-aarch64.dmg` |
| macOS (Intel) | `docqora-<version>-macos-x86_64.dmg` |
| Linux | `.AppImage`, `.deb`, `.rpm` or `.tar.gz`, for x86_64 and aarch64 |

The builds are not code-signed yet. Windows SmartScreen may ask before the first start (More info › Run anyway), and macOS asks you to allow the app in System Settings › Privacy & Security.

## Build

Install [Rust](https://rustup.rs), then:

```sh
cargo run --release -p docqora
```

Packages: `packaging/linux/package.sh`, `packaging/macos/package.sh`.

## License

MIT OR Apache-2.0. Docqora is based on open-source work by others; the required credits are in [NOTICE](NOTICE) and [ATTRIBUTION.md](ATTRIBUTION.md).
