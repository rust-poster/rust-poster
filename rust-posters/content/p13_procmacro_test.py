from .common import *

pm_flow = DIAGRAM(
    250,
    nodes={
        "src": dict(x=.01, y=.25, w=.2, h=.5, style="tint", label="Your code\n#[derive(Builder)]\nstruct Cmd {…}"),
        "ts": dict(x=.28, y=.25, w=.18, h=.5, style="outline", label="TokenStream\n(input)"),
        "fn": dict(x=.53, y=.25, w=.2, h=.5, style="accent", label="#[proc_macro_derive]\nfn builder(…)\nsyn → quote"),
        "out": dict(x=.80, y=.25, w=.19, h=.5, style="dark", label="TokenStream\n(generated impl)"),
    },
    edges=[("src", "ts", "compiler"), ("ts", "fn"), ("fn", "out")],
    labels=[(.5, .12, "runs inside the compiler at build time, in the proc-macro crate", {"anchor": "middle"})],
)

test_layout = DIAGRAM(
    250,
    nodes={
        "unit": dict(x=.01, y=.08, w=.31, h=.84, style="accent", label="Unit tests\nsrc/*.rs\n#[cfg(test)] mod tests\nsee private items"),
        "int": dict(x=.345, y=.08, w=.31, h=.84, style="dark", label="Integration tests\ntests/*.rs\neach file = own crate\npublic API only"),
        "doc": dict(x=.68, y=.08, w=.31, h=.84, style="tint", label="Doc tests\n/// ``` blocks\ncompiled as examples\nkeep docs honest"),
    },
)

POSTER = Poster(
    13, "proc_macro & test: Compiler-Facing Crates",
    "Writing procedural macros with the proc_macro API, and the libtest harness behind #[test], cargo test, doc tests and benchmarks",
    "pm", short="proc_macro · test", slug="procmacro-test", crates="proc_macro · test",
    cards=[
        Card("Procedural macros: the pipeline", pm_flow,
             P("A proc macro is a Rust function the compiler calls during expansion: `TokenStream` in, `TokenStream` out. The `proc_macro` crate is only linkable from crates declared with `proc-macro = true`, and its types work only while the compiler is running a macro.", size=.9),
             span=2),
        Card("Setting up a proc-macro crate",
             CODE("""
                # my_derive/Cargo.toml
                [lib]
                proc-macro = true

                [dependencies]
                syn = { version = "2", features = ["full"] }
                quote = "1"
                proc-macro2 = "1"
                """, lang="toml"),
             UL("A proc-macro crate can export *only* procedural macros.",
                "Re-export it from your main crate (`pub use my_derive::Builder;`) so users add one dependency.",
                "Compiled for the host, even when cross-compiling.")),
        Card("The three kinds",
             CODE("""
                use proc_macro::TokenStream;

                #[proc_macro_derive(Builder, attributes(builder))]
                pub fn derive_builder(input: TokenStream) -> TokenStream { … }

                #[proc_macro_attribute]
                pub fn route(attr: TokenStream, item: TokenStream) -> TokenStream { … }
                // usage: #[route(GET, "/")] fn index() {}

                #[proc_macro]
                pub fn sql(input: TokenStream) -> TokenStream { … }
                // usage: sql!(SELECT * FROM users)
                """),
             TABLE([["derive", "appends new items (impls) after the type; cannot change the input; can declare helper attributes"],
                    ["attribute", "receives attribute args and the item; replaces the item"],
                    ["function-like", "invoked like `macro_rules!`; any token input"]],
                   header=["Kind", "Behaviour"], widths=[.24, .76])),
        Card("A complete derive macro",
             CODE("""
                use proc_macro::TokenStream;
                use quote::quote;
                use syn::{parse_macro_input, DeriveInput};

                #[proc_macro_derive(HelloName)]
                pub fn hello_name(input: TokenStream) -> TokenStream {
                    let ast = parse_macro_input!(input as DeriveInput);
                    let name = &ast.ident;
                    let (impl_g, ty_g, where_c) = ast.generics.split_for_impl();
                    quote! {
                        impl #impl_g #name #ty_g #where_c {
                            pub fn hello() -> &'static str { stringify!(#name) }
                        }
                    }.into()
                }
                """),
             P("`syn` parses tokens into a syntax tree; `quote!` turns Rust-like templates back into tokens (`#var` interpolates, `#(#items),*` repeats).", size=.88)),
        Card("proc_macro API", Tag("proc_macro"),
             TABLE([
                 ["`TokenStream`", "`new()` `is_empty()` `FromStr` (`\"…\".parse()`) `Display` `IntoIterator<Item = TokenTree>` `Extend` `FromIterator`"],
                 ["`TokenTree`", "enum: `Group` · `Ident` · `Punct` · `Literal`"],
                 ["`Group`", "`new(delim, stream)` `delimiter()` `stream()` `span()` `span_open()` `span_close()`"],
                 ["`Delimiter`", "`Parenthesis` `Brace` `Bracket` `None` (invisible)"],
                 ["`Ident`", "`new(\"name\", span)` `new_raw(\"type\", span)` `span()` `Display`"],
                 ["`Punct`", "`new('+', Spacing::Alone)` `as_char()` `spacing()`: `Alone` or `Joint` (`+=` is Joint `+` then `=`)"],
                 ["`Literal`", "`u8_suffixed` `i32_unsuffixed` `f64_suffixed` `string` `character` `byte_string` `c_string` (1.79) `byte_character` …"],
                 ["`Span`", "`call_site()` `mixed_site()` `resolved_at` `located_at` `source_text()` `line()` `column()` `file()` `local_file()` (1.88)"],
                 ["`LexError`", "error from parsing a string into a `TokenStream`"],
                 ["`is_available()`", "are we inside a proc macro right now?"],
                 ["`quote!`, `Diagnostic`, `Span::def_site`", "unstable: use the `quote` and `proc-macro-error2` crates"],
             ], header=["Item", "API"], widths=[.24, .76])),
        Card("Hygiene, errors & debugging",
             UL("**Spans** decide name resolution and error locations. `Span::call_site()` resolves names as if written by the user; `Span::mixed_site()` gives `macro_rules!`-like hygiene for locals.",
                "Refer to std items by absolute path (`::core::option::Option`) so user shadowing cannot break generated code.",
                "**Errors**: never panic. Return `syn::Error::new_spanned(tokens, \"msg\").to_compile_error()`, which expands to `compile_error!` pointing at the right code.",
                "**Testing**: logic written against `proc_macro2` can be unit-tested outside the compiler; `trybuild` tests compile-fail cases.",
                "**Inspect output**: `cargo expand` (third-party) shows the expanded code.")),
        Card("The test harness", Tag("test"), test_layout,
             P("`cargo test` builds each crate with `--test`, which links the **libtest** harness (`test` crate). It collects every `#[test]` function, runs them in parallel threads, captures their output and reports results. The `test` crate's own API (`Bencher`, `TestDescAndFn` …) is unstable.", size=.9)),
        Card("Writing tests",
             CODE("""
                pub fn add(a: i32, b: i32) -> i32 { a + b }

                #[cfg(test)]
                mod tests {
                    use super::*;

                    #[test]
                    fn adds() { assert_eq!(add(2, 2), 4); }

                    #[test]
                    #[should_panic(expected = "divide by zero")]
                    fn panics() { div(1, 0); }

                    #[test]
                    #[ignore = "needs network"]
                    fn slow() { … }

                    #[test]
                    fn parses() -> Result<(), ParseIntError> {
                        assert_eq!("42".parse::<i32>()?, 42);
                        Ok(())
                    }
                }
                """),
             KV([("assert!(cond, \"fmt\", args)", "boolean check with message"),
                 ("assert_eq! / assert_ne!", "show both values on failure (`Debug + PartialEq`)"),
                 ("assert_matches!(v, pat)", "pattern assertion {1.96}"),
                 ("debug_assert*!", "only in debug builds")], tw=.4)),
        Card("cargo test cheat sheet",
             TABLE([
                 ["`cargo test`", "all unit, integration and doc tests"],
                 ["`cargo test name_filter`", "tests whose path contains the filter"],
                 ["`cargo test -- --exact path::to::test`", "exactly one test"],
                 ["`cargo test --lib` / `--doc` / `--test api`", "one kind / one integration file"],
                 ["`cargo test -- --nocapture`", "show `println!` output (also `--show-output`)"],
                 ["`cargo test -- --test-threads=1`", "run serially (or `RUST_TEST_THREADS=1`)"],
                 ["`cargo test -- --ignored` / `--include-ignored`", "run ignored tests"],
                 ["`cargo test -- --list`", "list tests without running"],
                 ["`cargo test --no-run`", "build only"],
                 ["`cargo test --release` / `--features x`", "profile and features"],
                 ["`cargo miri test`", "run tests under Miri (UB detection)"],
             ], header=["Command", "Effect"], widths=[.55, .45]),
             P("Arguments after `--` go to the test binary; before `--` they go to Cargo.", size=.85)),
        Card("Doc tests",
             CODE("""
                /// Adds two numbers.
                ///
                /// ```
                /// # use my_crate::add;          // `#` hides a line from the docs
                /// assert_eq!(add(1, 2), 3);
                /// ```
                ///
                /// ```should_panic
                /// my_crate::div(1, 0);
                /// ```
                pub fn add(a: i32, b: i32) -> i32 { a + b }
                """),
             KV([("```ignore", "not compiled"), ("```no_run", "compiled, not executed"),
                 ("```compile_fail", "must fail to compile"), ("```should_panic", "must panic"),
                 ("```edition2021", "specific edition"), ("```text", "not Rust at all")], tw=.36),
             P("Doc tests compile as separate crates using your public API. Since Edition 2024 they are merged into fewer binaries for speed.", size=.85)),
        Card("Integration tests & helpers",
             CODE("""
                // tests/api.rs        (separate crate: uses only the public API)
                use my_crate::Client;
                mod common;              // tests/common/mod.rs: shared helpers
                #[test]
                fn round_trip() { let c = common::client(); assert!(c.ping().is_ok()); }
                """),
             UL("Binary-only crates cannot be integration-tested directly. Move logic into `lib.rs`.",
                "`[dev-dependencies]` are available to tests, examples and benches only.")),
        Card("Benchmarks & custom harnesses",
             UL("`#[bench]` with `test::Bencher` is **nightly-only**.",
                "On stable use `criterion` or `divan`: put files in `benches/` with `harness = false` in `[[bench]]`.",
                "`std::hint::black_box(x)` keeps the optimizer from deleting benchmarked work.",
                "`harness = false` in `[[test]]` also lets you write custom test runners (property testing, snapshot tools, etc.)."),
             CODE("""
                [[bench]]
                name = "parse"
                harness = false
                """, lang="toml")),
        Card("Useful test attributes & cfgs",
             KV([("#[cfg(test)]", "compile only for tests"),
                 ("#[test]", "mark a test function (no args; returns `()` or `Result<(), E: Debug>`)"),
                 ("#[should_panic(expected = \"…\")]", "pass only if it panics with that substring"),
                 ("#[ignore] / #[ignore = \"why\"]", "skip unless `--ignored`"),
                 ("#[cfg_attr(miri, ignore)]", "skip slow tests under Miri"),
                 ("#[doc(test(attr(deny(warnings))))]", "crate-level doctest settings")], tw=.46)),
    ])
