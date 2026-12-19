# Rust Language & Standard Library Posters

A series of 15 large-format posters (72 × 48 in, landscape) summarizing the Rust language and its five standard-library crates: `core`, `alloc`, `std`, `proc_macro` and `test`. The content reflects stable Rust 1.100 (November 2026) and Edition 2024.

[![Sheet 01: Rust at a Glance](preview-sheet-01.png)](rust-posters-pdf/pdf/rust-poster-01-overview.pdf)

**[Download all 15 sheets as one PDF](rust-posters-all-sheets.pdf)** (1.4 MB)

## The posters

| # | Contents | Files |
|---|----------|-------|
| 01 | Rust at a Glance: overview, crate map, editions, releases, prelude, keywords | [PDF](rust-posters-pdf/pdf/rust-poster-01-overview.pdf) · [SVG](rust-posters-svg/svg/rust-poster-01-overview.svg) · [PNG](rust-posters-png/png/rust-poster-01-overview.png) |
| 02 | Language I: syntax, types, literals, operators, control flow, functions, modules | [PDF](rust-posters-pdf/pdf/rust-poster-02-syntax-types.pdf) · [SVG](rust-posters-svg/svg/rust-poster-02-syntax-types.svg) · [PNG](rust-posters-png/png/rust-poster-02-syntax-types.png) |
| 03 | Language II: ownership, borrowing, lifetimes, drop, interior mutability, Send/Sync | [PDF](rust-posters-pdf/pdf/rust-poster-03-ownership.pdf) · [SVG](rust-posters-svg/svg/rust-poster-03-ownership.svg) · [PNG](rust-posters-png/png/rust-poster-03-ownership.png) |
| 04 | Language III: structs, enums, patterns, traits, generics, trait objects | [PDF](rust-posters-pdf/pdf/rust-poster-04-types-traits.pdf) · [SVG](rust-posters-svg/svg/rust-poster-04-types-traits.svg) · [PNG](rust-posters-png/png/rust-poster-04-types-traits.png) |
| 05 | Language IV: errors, closures, iterators, macros, attributes, async, unsafe, FFI | [PDF](rust-posters-pdf/pdf/rust-poster-05-errors-macros-async-unsafe.pdf) · [SVG](rust-posters-svg/svg/rust-poster-05-errors-macros-async-unsafe.svg) · [PNG](rust-posters-png/png/rust-poster-05-errors-macros-async-unsafe.png) |
| 06 | core I: marker/ops/cmp/convert, mem, ptr, Option, Result, hint | [PDF](rust-posters-pdf/pdf/rust-poster-06-core-foundations.pdf) · [SVG](rust-posters-svg/svg/rust-poster-06-core-foundations.svg) · [PNG](rust-posters-png/png/rust-poster-06-core-foundations.png) |
| 07 | core II: iter, slice, str, char, numbers, fmt, cell, atomics, future/task/pin | [PDF](rust-posters-pdf/pdf/rust-poster-07-core-data.pdf) · [SVG](rust-posters-svg/svg/rust-poster-07-core-data.svg) · [PNG](rust-posters-png/png/rust-poster-07-core-data.png) |
| 08 | alloc: Box, Rc/Arc, Vec, String, collections, Cow, allocator API | [PDF](rust-posters-pdf/pdf/rust-poster-08-alloc.pdf) · [SVG](rust-posters-svg/svg/rust-poster-08-alloc.svg) · [PNG](rust-posters-png/png/rust-poster-08-alloc.png) |
| 09 | std I: what std adds, prelude, HashMap/HashSet, hashing, printing | [PDF](rust-posters-pdf/pdf/rust-poster-09-std-collections.pdf) · [SVG](rust-posters-svg/svg/rust-poster-09-std-collections.svg) · [PNG](rust-posters-png/png/rust-poster-09-std-collections.png) |
| 10 | std II: io, fs, path, ffi strings, env, process | [PDF](rust-posters-pdf/pdf/rust-poster-10-std-io-os.pdf) · [SVG](rust-posters-svg/svg/rust-poster-10-std-io-os.svg) · [PNG](rust-posters-png/png/rust-poster-10-std-io-os.png) |
| 11 | std III: threads, scoped threads, locks, OnceLock/LazyLock, channels, atomics | [PDF](rust-posters-pdf/pdf/rust-poster-11-std-concurrency.pdf) · [SVG](rust-posters-svg/svg/rust-poster-11-std-concurrency.svg) · [PNG](rust-posters-png/png/rust-poster-11-std-concurrency.png) |
| 12 | std IV: net, time, os extensions, panic, backtrace, errors, allocator, floats | [PDF](rust-posters-pdf/pdf/rust-poster-12-std-platform.pdf) · [SVG](rust-posters-svg/svg/rust-poster-12-std-platform.svg) · [PNG](rust-posters-png/png/rust-poster-12-std-platform.png) |
| 13 | proc_macro & test crates, doc tests, cargo test | [PDF](rust-posters-pdf/pdf/rust-poster-13-procmacro-test.pdf) · [SVG](rust-posters-svg/svg/rust-poster-13-procmacro-test.svg) · [PNG](rust-posters-png/png/rust-poster-13-procmacro-test.png) |
| 14 | Reference I: operator traits, common traits, format spec, conversions, sizes | [PDF](rust-posters-pdf/pdf/rust-poster-14-ref-traits-fmt.pdf) · [SVG](rust-posters-svg/svg/rust-poster-14-ref-traits-fmt.svg) · [PNG](rust-posters-png/png/rust-poster-14-ref-traits-fmt.png) |
| 15 | Reference II: complete module & macro index, Cargo/rustup, glossary | [PDF](rust-posters-pdf/pdf/rust-poster-15-ref-index.pdf) · [SVG](rust-posters-svg/svg/rust-poster-15-ref-index.svg) · [PNG](rust-posters-png/png/rust-poster-15-ref-index.png) |

## Which format to use

- **PDF**: best for printing and reading. Fonts are embedded and the text is searchable.
- **SVG**: best for editing. The text is live, so install the fonts in [`rust-posters-svg/fonts/`](rust-posters-svg/fonts/) first.
- **PNG**: 10800 × 7200 px (150 dpi), about 4–6 MB each.

## Repository layout

| Path | Contents |
|------|----------|
| `rust-posters-all-sheets.pdf` | All sheets in one PDF |
| `rust-posters-pdf/` | One PDF per sheet, plus a copy of the combined PDF |
| `rust-posters-svg/` | One SVG per sheet, plus the fonts they use |
| `rust-posters-png/` | One PNG per sheet |
| `preview-sheet-01.png` | The preview image above |
| `rust-posters/` | Python source that generates the posters |

## Building from source

You need Python 3.9+ and `rsvg-convert` from librsvg (`apt install librsvg2-bin` or `brew install librsvg`).

```sh
cd rust-posters
pip install -r requirements.txt
python3 build.py
```

Output goes to `rust-posters/out/`. To change a poster, edit its file in `rust-posters/content/` and rebuild; the layout reflows automatically. See [`rust-posters/README.md`](rust-posters/README.md) for build options and how the layout engine works.

## License

The posters and source code are released under [CC0 1.0 Universal](LICENSE), a public domain dedication: anyone may copy, modify, print, distribute and use them, even commercially, without asking permission or giving credit. Each sheet carries this notice in its footer.

The fonts, Inter and JetBrains Mono (including the subsets embedded in the PDFs), are not covered by CC0; they are licensed under the SIL Open Font License 1.1 ([Inter](rust-posters/fonts/OFL-Inter.txt), [JetBrains Mono](rust-posters/fonts/OFL-JetBrainsMono.txt)).

## Disclaimer

This is an independent study aid, not an official Rust Project publication. Rust and the Rust logo are trademarks of the Rust Foundation. For authoritative documentation, see [doc.rust-lang.org](https://doc.rust-lang.org).
