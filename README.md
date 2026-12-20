<p align="center"><img src="docs/images/banner.svg" width="100%" alt="Docqora, a fast, native word processor for Windows, macOS and Linux, published by Ryvont"></p>

<p align="center">
  <a href="https://github.com/TeamRyvont/Docqora/releases/latest"><img src="https://img.shields.io/github/v/release/TeamRyvont/Docqora?label=release&color=0f766e" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/Windows%20%7C%20macOS%20%7C%20Linux-0f766e" alt="Runs on Windows, macOS and Linux">
  <img src="https://img.shields.io/badge/built%20with-Rust-f59e0b" alt="Built with Rust">
  <img src="https://img.shields.io/badge/license-MIT%20or%20Apache--2.0-334155" alt="License: MIT or Apache-2.0">
</p>

<p align="center">
  <a href="#download"><b>Download</b></a> ·
  <a href="#what-you-get">What you get</a> ·
  <a href="#how-fast-is-it">Speed</a> ·
  <a href="#the-math-behind-a-page">The math</a> ·
  <a href="#where-the-speed-comes-from">Optimizations</a> ·
  <a href="#problems-we-hit-and-how-we-solved-them">Problems solved</a> ·
  <a href="#build-it-yourself">Build</a>
</p>

Docqora opens your Word files, lets you write without waiting, and exports a clean PDF. It is a real desktop program, not a web page in a window: no account, no browser engine, and your documents stay on your computer.

![Typing a document in Docqora, adding a chart, going through the tabs and switching to the dark theme](docs/images/demo.gif)

<p align="center"><a href="docs/images/demo.mp4">Watch it as a video</a></p>

| 1,289 pages | 686 commands | 500 steps | 13 fonts |
|:---:|:---:|:---:|:---:|
| Word file to PDF in 3.2 seconds on a Core i3 laptop | in the app, and most of them from the command line too | of undo, without copying the whole document each time | built in, so Hindi, Thai, Japanese, Arabic and more work at once |

## What you get

### Write and lay out

Styles, tables, pictures, shapes, charts, headers and footers, footnotes, columns, page numbers and a table of contents, in a ribbon you already know how to use.

![A document with headings and a column chart, with the Insert tab open](docs/images/editor.png)

### Equations

Type an equation the way you would say it, such as `x=(-b±√(b^2-4ac))/2a`, and Docqora builds it. Equations stay editable and are saved into the Word file as real equations.

![Four equations in Docqora: the quadratic formula, the normal curve, a sum of squares and the Gaussian integral](docs/images/equations.png)

### Review together

Track changes, comment in the margin, accept or reject each change, and compare two versions of a document.

![A document under review, with inserted and deleted words marked and a comment in the margin](docs/images/review.png)

### Your language

The interface comes in English and 38 translations. Text runs left to right or right to left, and different scripts can share a page. Here the interface is in Hindi:

![Docqora with a Hindi interface and a document in Hindi, Japanese, Thai, Hebrew and English](docs/images/languages.png)

### Long documents

This is one document of 1,289 pages and 456,800 words, open with its headings in the side pane.

![A 1,289 page document open in two page view, with the Navigation pane listing its sections](docs/images/long-document.png)

### Dark theme

![The same document in the dark theme](docs/images/dark.png)

### File formats

| | Formats |
|---|---|
| Open and save | `.docx` `.odt` `.rtf` `.html` `.md` `.tex` `.txt` |
| Open only | `.doc` (Word 97 to 2003) |
| Export | `.pdf` `.png` |

### A command line too

`docqora-cli` does the same work without a window:

```sh
docqora-cli convert report.docx report.pdf
docqora-cli info report.docx          # pages, words and properties as JSON
docqora-cli render report.docx --help # one page as a picture
```

## How fast is it?

![Line chart of the time to turn a Word file into a PDF: 323 pages in 0.89 seconds, 645 in 1.70 and 1,289 in 3.22](docs/images/speed.svg)

| Pages | Words | Markdown to Word | Word to PDF |
|---:|---:|---:|---:|
| 41 | 14,246 | 53 ms | 242 ms |
| 162 | 57,100 | 92 ms | 469 ms |
| 323 | 114,200 | 128 ms | 888 ms |
| 645 | 228,400 | 227 ms | 1,705 ms |
| 1,289 | 456,800 | 430 ms | 3,225 ms |

A straight line fits all six measured points:

$$T(p) \approx 125 + 2.41\,p \ \text{ms} \qquad (R^2 = 0.9994)$$

So there is a fixed cost of about an eighth of a second, and then each page takes about 2.4 ms. Twice the pages take twice the time, not four times.

<details>
<summary>How this was measured</summary>

Docqora 1.0.0 for Windows on an Intel Core i3-1315U with 8 GB of memory. Each figure is the median of 7 runs after one warm-up run, and includes starting the program (about 22 ms). The documents are plain paragraphs of 60 words with a heading every 20 paragraphs. Pictures, tables and complex layouts take longer, and another computer will give other numbers.

</details>

## The math behind a page

A word processor is mostly geometry: thousands of small boxes that must land in exactly the right place. These are the formulas Docqora uses.

### 1. One unit for everything

File formats measure in different units. Layout works only in points, and everything is converted on the way in:

$$1\ \text{in} = 72\ \text{pt} = 1440\ \text{twips} = 914400\ \text{EMU}$$

### 2. Making a line reach the margin

A justified line has some room left over. Docqora shares it equally between the spaces. With margin width $W$, text width $w$ and $n$ spaces, each space grows by:

$$g = \frac{W - w}{n}$$

With 18 pt left over and 12 spaces, each space grows by 1.5 pt.

### 3. Squeezing one more word in

Sometimes the next word almost fits. Microsoft Word then shrinks the spaces a little, so Docqora must do the same or the line breaks would move. The text may run over by at most:

$$r = \min\left(\frac{S}{4},\ \ w_{\text{word}}\left(0.3337 + \frac{0.215}{n}\right)\right)$$

Here $S$ is the total width of the line's $n$ spaces and $w_{\text{word}}$ is the width of the word with its space. The constants come from measuring Word itself. With 13 spaces, a word may run over by 35% of its width, as long as no more than a quarter of the space width is used up.

### 4. Finding what changed between two versions

Comparing documents means finding the longest run of content they share, in order:

$$
L(i,j)=
\begin{cases}
1+L(i+1,\,j+1) & a_i=b_j\\
\max\big(L(i+1,\,j),\ L(i,\,j+1)\big) & a_i\neq b_j
\end{cases}
$$

That table needs $n \times m$ cells, which grows quickly. So the matching start and end are cut off first, the rest is done in windows of 4,000 items, and one comparison may fill 50 million cells at most. A small edit in a big document then needs only a small table.

### 5. Guessing the word you meant

Spelling suggestions are ranked by how many edits separate two words: a letter added, removed, replaced, or two neighbours swapped. In languages with accents, a mix-up such as `a` for `ą` costs 1 while any other edit costs 2, so the likely slip comes first.

### 6. Pictures that can't eat your memory

A page picture holds at most $P_{\max} = 10^8$ pixels. A larger request is scaled by:

$$s = \sqrt{\frac{P_{\max}}{w \cdot h}}$$

A request for 20,000 × 20,000 pixels gives $s = 0.5$, so it becomes 10,000 × 10,000 and keeps its shape.

## Where the speed comes from

```mermaid
flowchart LR
    A[You type] --> B[Command changes one block]
    B --> C{Paragraph seen before?}
    C -- yes --> D[Reuse its lines]
    C -- no --> E[Shape text and break lines]
    D --> F[Place on pages]
    E --> F
    F --> G[Screen]
    F --> H[PDF or picture]
```

| Optimization | What it does for you |
|---|---|
| **Paragraph memory** | Finished lines are kept for every paragraph. Edit one paragraph and the others are reused, not worked out again. |
| **Shared blocks** | An undo step shares every unchanged block with the document. It stores the blocks you changed and a list of pointers, not a second copy of your text and pictures. |
| **Words measured once** | Each word's width is looked up after the first time, even when the line wraps around a picture. |
| **Pictures decoded once** | Decoded pictures stay in a cache of up to 256 MB. The least recently used ones leave first. |
| **Several cores** | Pages are drawn on up to 8 threads, leaving one core free for the rest of your computer. |
| **Recovery in the background** | Recovery copies are written on a separate thread, so saving them doesn't hold up typing. |
| **Growth tests** | Tests count the steps the layout takes. If a document 8 times as long takes more than 12 times the steps, the test fails. |

## Problems we hit and how we solved them

Docqora started from an open-source word processor (credited in [NOTICE](NOTICE)), and the layout engine comes from that work. Turning it into Docqora, with its own name, look and packages for three systems, brought problems of its own:

| Problem | What we found | Fix |
|---|---|---|
| Saved files carried the wrong program name | The name inside every `.docx` came from a shared library, not from the app. | Docqora now sets its own name each time it writes a file |
| PDF tests with Thai text failed | Our build had left out the extra fonts | All 13 script fonts are built in, and a release build stops if they are missing |
| The macOS builds stopped before they began | The build service had retired the macOS version we asked for | Moved to a supported version, with separate Apple silicon and Intel builds |
| Screen captures failed at random | New documents open in a second window, and the app can only capture its first | The capture script stays in one window and takes each frame after the edit it shows |
| An update could have fetched the wrong app | The update check belonged to the original project | It now looks only at this repository's releases |
| Two apps could have clashed on one PC | The Windows installer script still had the original's identity numbers | Docqora has its own |

Every code change pushed to `main` now builds the macOS and Linux packages and runs the tests. The app is also started on a virtual screen, where a script writes a document and checks that each command works.

## How it is built

```mermaid
flowchart TB
    UI[Window and ribbon] --> EN[Engine: commands, undo, files]
    CLI[docqora-cli] --> EN
    EN --> LA[Layout: lines, tables, pages]
    EN --> IO[Word, OpenDocument, RTF, HTML, Markdown, LaTeX]
    LA --> FO[Fonts and text shaping]
    LA --> RE[Drawing]
    LA --> PDF[PDF export]
    IO --> DOC[(Document model)]
    LA --> DOC
```

Each box is a separate Rust crate, about 500,000 lines in all with 8,128 tests. Unsafe Rust is forbidden in all of Docqora's own crates.

## Download

Everything is on the [Releases page](https://github.com/TeamRyvont/Docqora/releases/latest).

| System | File | How to start |
|---|---|---|
| **Windows 10/11** (x64) | `…-windows-x64-portable.zip` | Unzip and run `docqora.exe`. Nothing to install. |
| **macOS** (Apple silicon) | `…-macos-aarch64.dmg` | Open it and drag Docqora to Applications |
| **macOS** (Intel) | `…-macos-x86_64.dmg` | Open it and drag Docqora to Applications |
| **Linux** (x86_64, aarch64) | `.AppImage` `.deb` `.rpm` `.tar.gz` | Install the package, or make the AppImage executable and run it |

> [!NOTE]
> The builds are not code-signed yet. On Windows, choose **More info › Run anyway** the first time. On macOS, allow Docqora in **System Settings › Privacy & Security**. The macOS version has been built but not yet tried on a Mac by us, so please [report](https://github.com/TeamRyvont/Docqora/issues) anything odd.

## Build it yourself

Install [Rust](https://rustup.rs), then:

```sh
git clone https://github.com/TeamRyvont/Docqora
cd Docqora
cargo run --release -p docqora
```

The first build takes a while. To include all the script fonts, as the releases do, clone [craft-fonts](https://github.com/storytold/craft-fonts) and set `CRAFT_FONTS_DIR` to its folder.

Packages are made by `packaging/linux/package.sh`, `packaging/macos/package.sh` and `packaging/windows/portable.ps1`.

## License

Docqora is published by Ryvont under MIT or Apache-2.0, whichever you prefer. It builds on open-source work by others, credited in [NOTICE](NOTICE) and [ATTRIBUTION.md](ATTRIBUTION.md).
