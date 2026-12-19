# Rust Language & Standard Library poster series

This project generates 15 posters at **72 × 48 in** (landscape). Together they summarize the Rust core language and the five standard-library crates: `core`, `alloc`, `std`, `proc_macro` and `test`. The content reflects stable Rust 1.100 (November 2026) and Edition 2024.

| # | Sheet |
|---|-------|
| 01 | Rust at a Glance: overview, crate map, editions, releases, prelude, keywords |
| 02 | Language I: syntax, types, literals, operators, control flow, functions, modules |
| 03 | Language II: ownership, borrowing, lifetimes, drop, interior mutability, Send/Sync |
| 04 | Language III: structs, enums, patterns, traits, generics, trait objects |
| 05 | Language IV: errors, closures, iterators, macros, attributes, async, unsafe, FFI |
| 06 | core I: marker/ops/cmp/convert, mem, ptr, Option, Result, hint |
| 07 | core II: iter, slice, str, char, numbers, fmt, cell, atomics, future/task/pin |
| 08 | alloc: Box, Rc/Arc, Vec, String, collections, Cow, allocator API |
| 09 | std I: what std adds, prelude, HashMap/HashSet, hashing, printing |
| 10 | std II: io, fs, path, ffi strings, env, process |
| 11 | std III: threads, scoped threads, locks, OnceLock/LazyLock, channels, atomics |
| 12 | std IV: net, time, os extensions, panic, backtrace, errors, allocator, floats |
| 13 | proc_macro & test crates, doc tests, cargo test |
| 14 | Reference I: operator traits, common traits, format spec, conversions, sizes |
| 15 | Reference II: complete module & macro index, Cargo/rustup, glossary |

## Outputs

* `out/svg/*.svg`: the master files. Every piece of text is a live `<text>` element, not an outline, so you can edit it in Inkscape, Illustrator or Affinity once the fonts are installed.
* `out/pdf/*.pdf`: one PDF per sheet, 72 × 48 in, rendered from the SVG. The fonts are embedded and the text stays real text, so you can select, search and edit it.
* `out/png/*.png`: raster versions (150 dpi by default, which gives 10800 × 7200 px).
* `out/rust-posters-all-sheets.pdf`: all sheets in one PDF.

## Fonts (all SIL Open Font License 1.1)

* **Inter** and **Inter Display** for body text and headings (https://github.com/rsms/inter)
* **JetBrains Mono NL** for code (https://github.com/JetBrains/JetBrainsMono). This is the variant without ligatures, so code renders and edits character by character.

The font files and their licenses are in `fonts/`. The build registers them automatically. To edit the SVG or PDF files in other software, install the fonts on your system first.

## Building

Requirements: Python 3.9+ and `rsvg-convert` (librsvg ≥ 2.50).

```sh
# Debian/Ubuntu: sudo apt install librsvg2-bin
# macOS:         brew install librsvg
# Windows:       use WSL, or MSYS2: pacman -S mingw-w64-x86_64-librsvg
pip install -r requirements.txt

python3 build.py                      # all sheets: SVG + PDF + PNG (150 dpi)
python3 build.py --only 3,7           # selected sheets
python3 build.py --formats svg,pdf    # skip PNG
python3 build.py --dpi 300            # print-resolution PNG (21600 × 14400 px, large!)
python3 build.py --out /tmp/posters   # different output folder
```

## How it works

* `engine/layout.py` is a small layout engine. It measures text with the real font metrics (via fontTools), wraps rich text, highlights code with Pygments and draws tables and box-and-arrow diagrams. It packs cards into 5 columns, and it searches for the largest type scale (capped) at which all the cards fit on the sheet.
* `content/pNN_*.py` holds one file per sheet. Each one builds a `Poster` from `Card`s. Each card holds blocks:
  `P` (paragraph), `UL` (bullets), `CODE` (Rust/TOML/shell), `KV` (term → description), `TABLE`, `H` (sub-heading), `NOTE` (call-out) and `DIAGRAM`.
* Inline markup works in any text: `` `code` ``, `**bold**`, `*italic*`, and `{1.95}` for a "since Rust 1.95" badge.
* Colours per crate group, page size, margins and the column count are set at the top of the poster section in `engine/layout.py`.

To change content, edit the relevant `content/pNN_*.py` file and rebuild. The layout reflows automatically. If a code line is too long for its column, the code font shrinks and the build prints a `small code` warning.

## License: CC0 1.0 Universal (public domain)

To the extent possible under law, the author has waived all copyright and related or neighbouring rights to these posters and to this generator (scripts and content files). See `LICENSE` for the CC0 1.0 legal code. Anyone may copy, modify, print, distribute and use them for any purpose, including commercially, without asking permission or giving credit.

Every sheet carries this notice in its footer. The SVGs also record it in RDF `<metadata>`, and the PDFs record it in their document info (`/Rights`, `/License`).

**Exception:** the fonts in `fonts/` (and the subsets embedded in the PDFs) are not covered by CC0. They remain under the SIL Open Font License 1.1, which permits embedding them, redistributing them and using them commercially. See `fonts/OFL-*.txt`.

## Disclaimer

This is an independent study aid, not an official Rust Project publication. Rust and the Rust logo are trademarks of the Rust Foundation. Always check details against https://doc.rust-lang.org.
