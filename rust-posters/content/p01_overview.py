from .common import *

crate_map = DIAGRAM(
    560,
    nodes={
        "std": dict(x=.01, y=.02, w=.63, h=.27, style="accent",
                    label="std  —  the hosted standard library\nOS services: io · fs · net · thread · process · env · time · sync · HashMap\nre-exports all of core + alloc at the same paths (std::mem == core::mem)"),
        "alloc": dict(x=.01, y=.37, w=.63, h=.25, style="dark",
                      label="alloc  —  heap allocation, no OS\nBox · Rc · Arc · Vec · String · VecDeque · BTreeMap · BinaryHeap · format!\nneeds a #[global_allocator] when used from #![no_std]"),
        "core": dict(x=.01, y=.70, w=.63, h=.28, style="tint",
                     label="core  —  dependency-free foundation\nprimitives · Option/Result · traits · iter · fmt · mem · ptr · cell · atomics · future\nno heap, no OS; runs on bare metal, kernels, wasm"),
        "pm": dict(x=.70, y=.02, w=.29, h=.42, style="outline",
                   label="proc_macro\nTokenStream, Span, Ident…\ncompiler API used by\n#[proc_macro*] functions\n(only in proc-macro crates;\nlinks std)"),
        "test": dict(x=.70, y=.56, w=.29, h=.42, style="outline",
                     label="test\nthe libtest harness that\nruns #[test] functions\nvia cargo test\n(API unstable; links std)"),
    },
    edges=[("std", "alloc", "builds on"), ("alloc", "core", "builds on")],
)

POSTER = Poster(
    1, "Rust at a Glance", "Map of the language and the five standard-library crates: core · alloc · std · proc_macro · test",
    "overview", short="Overview", slug="overview", crates="core · alloc · std · proc_macro · test",
    cards=[
        Card("What Rust is",
             P("A compiled, statically typed systems language that guarantees **memory safety and data-race freedom without a garbage collector**. "
               "The compiler enforces *ownership* and *borrowing* at compile time; abstractions such as iterators, generics and closures compile down to the code you would write by hand."),
             UL("**Zero-cost abstractions:** generics are monomorphized; iterators optimize to loops.",
                "**Fearless concurrency:** `Send` and `Sync` let the type system reject data races.",
                "**Explicit errors:** `Result<T, E>` and the `?` operator. Exceptions do not exist; `panic!` is for bugs.",
                "**Expressive types:** enums with data, pattern matching, traits, `Option` instead of null.",
                "**Escape hatch:** `unsafe` blocks unlock raw pointers and FFI. They are small, auditable and encapsulated behind safe APIs."),
             ),
        Card("The standard library family", crate_map,
             P("Every hosted crate gets `std` and its prelude automatically. `#![no_std]` crates link only `core`, and can opt into `alloc` with `extern crate alloc;`."),
             span=2),
        Card("Hello, Cargo",
             CODE("""
                $ cargo new hello && cd hello
                $ cargo run              # build + run (debug)
                $ cargo build --release  # optimized build in target/release
                $ cargo check            # type-check only, fastest feedback
                $ cargo test             # unit, integration and doc tests
                $ cargo clippy           # lints
                $ cargo fmt              # rustfmt
                $ cargo doc --open       # API docs for your crate + deps
                """, lang="sh"),
             CODE("""
                // src/main.rs
                fn main() {
                    let name = "world";
                    println!("Hello, {name}!");
                }
                """),
             ),
        Card("Which crate do I get?",
             TABLE([
                 ["Normal binary or library", "`std` (includes core and alloc), plus the std prelude"],
                 ["`#![no_std]` (embedded, kernels, wasm, firmware)", "`core` only; `extern crate alloc;` adds heap types when a global allocator exists"],
                 ["`[lib] proc-macro = true`", "`proc_macro` is available as an extern crate"],
                 ["`#[test]` / `cargo test`", "`test` harness linked automatically; `harness = false` lets you supply your own"],
             ], header=["Crate kind", "Standard crates available"], widths=[.42, .58])),
        Card("Safe Rust guarantees …",
             UL("No use-after-free, double free or dangling references",
                "No data races (unsynchronized shared mutation across threads)",
                "No null-pointer dereference (`Option<&T>` instead)",
                "No out-of-bounds access (indexing is bounds-checked → panic)",
                "No reads of uninitialized memory",
                "No invalid values: `bool`, `char`, enums and references are always valid"),
             H("… but does not prevent"),
             UL("Deadlocks, race *conditions* (logic-level), livelock",
                "Memory leaks: `mem::forget`, `Box::leak` and `Rc` cycles are all safe",
                "Integer overflow in release builds (it wraps; debug builds panic)",
                "Panics (`unwrap` on `None`, index out of range, `RefCell` double borrow)",
                "Logic errors, stack overflow from unbounded recursion"),
             ),
        Card("Editions",
             P("Editions are opt-in, per-crate language versions (`edition = \"2024\"` in Cargo.toml). Crates of different editions link together freely. `cargo fix --edition` migrates code."),
             TABLE([
                 ["2015", "1.0", "Original language"],
                 ["2018", "1.31", "Module path changes (`crate::`), `dyn Trait`, `async`/`await` keywords reserved, NLL"],
                 ["2021", "1.56", "Disjoint closure captures, `array.into_iter()` by value, `TryFrom`/`TryInto`/`FromIterator` in prelude, or-patterns in `macro_rules`, `panic!` always formats"],
                 ["2024", "1.85", "RPIT captures all in-scope lifetimes, `unsafe extern` blocks, `#[unsafe(no_mangle)]`, `gen` reserved, `if let` / tail-expression temporary scope changes, never-type fallback to `!`, `static mut` refs denied, `Future`/`IntoFuture` in prelude, `set_var`/`remove_var` unsafe, Cargo resolver 3, let chains"],
             ], header=["Edition", "Rust", "Key changes"], widths=[.15, .12, .73])),
        Card("Release train & toolchains",
             UL("**Stable** every 6 weeks, **beta** is next stable, **nightly** is built daily.",
                "Unstable features are gated: `#![feature(name)]` works on nightly only.",
                "`rustup` manages toolchains: `rustup update`, `rustup default stable`, `rustup target add wasm32-unknown-unknown`, `rustup component add clippy rust-src`.",
                "Pin per project: `rust-toolchain.toml`. Declare MSRV with `rust-version = \"1.85\"`; resolver 3 prefers dependency versions compatible with it.",
                "Stability promise: code that compiles on stable 1.x keeps compiling on later 1.y (soundness fixes excepted)."),
             ),
        Card("Recent stable releases (2026)",
             TABLE([
                 ["1.93", "Jan", "`cfg` on statements inside `asm!`; `fmt::from_fn`; `Vec`/`String::into_raw_parts`; `slice::as_array`"],
                 ["1.94", "Mar", "`slice::array_windows`; Cargo reads TOML 1.1; AVX-512 FP16 and NEON FP16 intrinsics"],
                 ["1.95", "Apr", "`cfg_select!`; `if let` guards in `match`; `core::range` module; `hint::cold_path`; `Vec::push_mut`; atomic `update`/`try_update`"],
                 ["1.96", "May", "New `core::range::{Range, RangeFrom, …}` types (Copy, IntoIterator); `assert_matches!`"],
                 ["1.97", "Jul", "v0 symbol mangling by default; `highest_one`/`lowest_one`/`bit_width` on integers"],
                 ["1.98", "Aug", "`fmt::NumBuffer` and integer `format_into`; `str::substr_range`; `strip_circumfix`; float `algebraic_*`"],
                 ["1.99", "Oct", "Define C-variadic functions (`...`), `core::ffi::VaList`; `Box::into_non_null`; `Vec::into_parts`; `fs::set_times`"],
                 ["1.100", "Nov", "**Never type `!` stable** (`Infallible` is now `!`); **`Allocator` API** (`Global`, `Box::new_in`, `Vec::new_in`); `mem::DropGuard`; `bool::toggle`; `str::trim_prefix`; `Vec::from_fn`"],
             ], header=["Ver.", "Mo.", "Highlights"], widths=[.13, .11, .76]),
             span=1),
        Card("The prelude (Edition 2024)",
             P("Names in scope in every module without `use`:"),
             KV([
                 ("!Marker traits", "`Copy` `Send` `Sized` `Sync` `Unpin`"),
                 ("!Operators & closures", "`Drop` `Fn` `FnMut` `FnOnce` `AsyncFn` `AsyncFnMut` `AsyncFnOnce`"),
                 ("!Functions", "`drop` `size_of` `size_of_val` `align_of` `align_of_val`"),
                 ("!Smart ptr & owned", "`Box` `ToOwned` `Clone` `String` `ToString` `Vec`"),
                 ("!Comparison", "`PartialEq` `PartialOrd` `Eq` `Ord`"),
                 ("!Conversion", "`AsRef` `AsMut` `Into` `From` `TryFrom` `TryInto`"),
                 ("!Defaults", "`Default`"),
                 ("!Iteration", "`Iterator` `Extend` `IntoIterator` `DoubleEndedIterator` `ExactSizeIterator` `FromIterator`"),
                 ("!Enums", "`Option` `Some` `None` `Result` `Ok` `Err`"),
                 ("!Async (2024)", "`Future` `IntoFuture`"),
             ], tw=.34),
             P("Macros like `println!`, `vec!` and `assert!` come from the *macro prelude*. Sheet 15 lists every macro.", size=.85)),
        Card("Keywords",
             KV([
                 ("!Strict", "`as` `async` `await` `break` `const` `continue` `crate` `dyn` `else` `enum` `extern` `false` `fn` `for` `if` `impl` `in` `let` `loop` `match` `mod` `move` `mut` `pub` `ref` `return` `self` `Self` `static` `struct` `super` `trait` `true` `type` `unsafe` `use` `where` `while`"),
                 ("!Reserved", "`abstract` `become` `box` `do` `final` `gen` `macro` `override` `priv` `try` `typeof` `unsized` `virtual` `yield`"),
                 ("!Weak (contextual)", "`union` · `'static` · `macro_rules` · `raw` (in `&raw const`) · `safe` (in `unsafe extern` blocks)"),
                 ("!Raw identifiers", "`r#match`, `r#type`: use a keyword as an identifier"),
             ], tw=.27, code=False)),
        Card("Project layout",
             CODE("""
                my_crate/
                ├── Cargo.toml       # manifest: deps, features, profiles
                ├── Cargo.lock       # exact resolved versions
                ├── build.rs         # optional build script
                ├── src/
                │   ├── main.rs      # binary crate root
                │   ├── lib.rs       # library crate root
                │   ├── net.rs       # `mod net;` → this file
                │   ├── net/tcp.rs   # `mod tcp;` inside net.rs
                │   └── bin/tool.rs  # extra binaries
                ├── tests/           # integration tests
                ├── benches/         # benchmarks
                └── examples/        # cargo run --example x
                """, lang="text"),
             CODE("""
                [package]
                name = "my_crate"
                version = "0.1.0"
                edition = "2024"
                rust-version = "1.85"

                [dependencies]
                serde = { version = "1", features = ["derive"] }

                [profile.release]
                lto = true
                """, lang="toml")),
        Card("Toolchain at a glance",
             KV([
                 ("rustc", "The compiler. Cargo normally drives it."),
                 ("cargo", "Build system and package manager (crates.io)"),
                 ("rustup", "Toolchain installer and switcher (stable/beta/nightly, targets)"),
                 ("rustfmt", "Code formatter: `cargo fmt`"),
                 ("clippy", "Lints for correctness, style, complexity and performance: `cargo clippy`"),
                 ("rustdoc", "Documentation generator and doctest runner"),
                 ("rust-analyzer", "Language server for IDEs"),
                 ("miri", "Interpreter that detects undefined behaviour in `unsafe` code: `cargo miri test`"),
                 ("rustup doc --std", "Opens the standard library docs offline"),
             ], tw=.33)),
        Card("How to read this series",
             TABLE([
                 ["01", "Overview (this sheet)"],
                 ["02", "Language I: syntax, types, control flow, modules"],
                 ["03", "Language II: ownership, borrowing, lifetimes"],
                 ["04", "Language III: structs, enums, patterns, traits, generics"],
                 ["05", "Language IV: errors, closures, iterators, macros, async, unsafe"],
                 ["06", "`core` I: traits, `mem`, `ptr`, `Option`, `Result`"],
                 ["07", "`core` II: iterators, slices, `str`, numbers, `fmt`, cells, atomics"],
                 ["08", "`alloc`: `Box`, `Rc`/`Arc`, `Vec`, `String`, collections, allocators"],
                 ["09", "`std` I: prelude, `HashMap`/`HashSet`, hashing, printing"],
                 ["10", "`std` II: I/O, files, paths, env, processes"],
                 ["11", "`std` III: threads and synchronization"],
                 ["12", "`std` IV: networking, time, OS extensions, panics, floats"],
                 ["13", "`proc_macro` and `test` crates, doc tests"],
                 ["14", "Reference: operators, traits, formatting, conversions"],
                 ["15", "Reference: complete module and macro index"],
             ], header=["#", "Sheet"], widths=[.1, .9]),
             NOTE("`Vec::push_mut` {1.95} means the item became stable in Rust 1.95. Items without a badge were stable before 2026. "
                  "`core::mem` and `std::mem` are the same module: std re-exports core and alloc.", label="Legend")),
        Card("Learning resources",
             UL("*The Rust Programming Language* (\"the book\"): doc.rust-lang.org/book",
                "*Rust by Example*: doc.rust-lang.org/rust-by-example",
                "*The Rust Reference*: the language specification",
                "*The Rustonomicon*: unsafe Rust and its invariants",
                "*Rust API Guidelines* and the *Edition Guide*",
                "std docs: doc.rust-lang.org/std (every item links to its source)",
                "`rustlings`: small exercises; Rust Playground: play.rust-lang.org")),
    ])
