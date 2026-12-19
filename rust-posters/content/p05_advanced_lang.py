from .common import *

future_poll = DIAGRAM(
    400,
    nodes={
        "exec": dict(x=.01, y=.06, w=.27, h=.26, style="dark", label="Executor\n(tokio, smol, …)"),
        "fut": dict(x=.57, y=.06, w=.42, h=.26, style="accent", label="Future\npoll(Pin<&mut Self>,\n&mut Context)"),
        "io": dict(x=.31, y=.56, w=.38, h=.20, style="tint", label="Event source\nsocket, timer, channel"),
    },
    edges=[("exec", "fut", "poll(cx)", {"start": (1, .35), "end": (0, .35), "side": 1}),
           ("fut", "exec", "Pending / Ready(v)", {"start": (0, .65), "end": (1, .65), "side": -1}),
           ("fut", "io", "registers waker", {"start": (.65, 1), "end": (1, .5), "via": [(.843, .66)], "at": (.843, .46)}),
           ("io", "exec", "waker.wake()", {"start": (0, .5), "end": (.5, 1), "via": [(.145, .66)], "at": (.145, .50)})],
    labels=[(.5, .88, "Pending: task parked until wake(), then polled again.  Ready(v): done", {"anchor": "middle"}),
            (.5, .97, "async fn / async {} blocks compile to state machines that implement Future", {"anchor": "middle"})],
)

POSTER = Poster(
    5, "Language IV: Errors, Closures, Iterators, Macros, Async & Unsafe",
    "Error handling, functional features, metaprogramming with macros and attributes, asynchronous code, unsafe Rust and FFI",
    "lang", short="Errors · macros · async", slug="errors-macros-async-unsafe", crates="the core language",
    cards=[
        Card("Recoverable vs unrecoverable errors",
             TABLE([["`Result<T, E>`", "expected failures: I/O, parsing, validation", "caller decides"],
                    ["`Option<T>`", "absence of a value, not an error", "caller decides"],
                    ["`panic!`", "bugs and broken invariants", "unwinds (or aborts) the thread"]],
                   header=["Mechanism", "Use for", "Effect"], widths=[.26, .46, .28]),
             UL("`unwrap()` and `expect(\"why\")` panic on `Err`/`None`; fine in tests, prototypes and for proven invariants.",
                "`panic = \"abort\"` in `[profile.release]` skips unwinding (smaller binaries).",
                "Panics inside a spawned thread surface as `Err` from `join()`.")),
        Card("The ? operator",
             CODE("""
                fn read_config(path: &str) -> Result<Config, AppError> {
                    let text = std::fs::read_to_string(path)?;  // From<io::Error>
                    let cfg: Config = toml::from_str(&text)?;
                    Ok(cfg)
                }
                fn first_char_upper(s: &str) -> Option<char> {
                    Some(s.chars().next()?.to_ascii_uppercase())
                }
                fn main() -> Result<(), Box<dyn std::error::Error>> {
                    let cfg = read_config("app.toml")?;
                    Ok(())
                }
                """),
             P("`expr?` returns early with `Err(From::from(e))` or `None`. It works in functions returning `Result`, `Option`, `ControlFlow` or `Poll`. It does not mix `Option` and `Result`: convert with `ok_or` or `.ok()`.", size=.9)),
        Card("Defining error types",
             CODE("""
                #[derive(Debug)]
                pub enum AppError { Io(std::io::Error), Parse { line: usize, msg: String } }

                impl std::fmt::Display for AppError {
                    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
                        match self {
                            AppError::Io(e) => write!(f, "I/O error: {e}"),
                            AppError::Parse { line, msg } => write!(f, "line {line}: {msg}"),
                        }
                    }
                }
                impl std::error::Error for AppError {
                    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
                        match self { AppError::Io(e) => Some(e), _ => None }
                    }
                }
                impl From<std::io::Error> for AppError {
                    fn from(e: std::io::Error) -> Self { AppError::Io(e) }
                }
                """),
             P("Libraries: concrete enums (often via `thiserror`). Applications: `Box<dyn Error + Send + Sync>` or `anyhow::Error`. `core::error::Error` (1.81) also works in `no_std`.", size=.9)),
        Card("Closures",
             CODE("""
                let add = |a: i32, b: i32| -> i32 { a + b };
                let inc = |x| x + 1;                 // types inferred from first use
                let mut count = 0;
                let mut bump = || count += 1;        // captures &mut count → FnMut
                bump(); bump();
                let name = String::from("x");
                let owned = move || name.len();      // moves `name` in
                std::thread::spawn(move || println!("{owned:?}"));
                fn apply<F: Fn(i32) -> i32>(f: F) -> i32 { f(1) }
                fn make() -> Box<dyn Fn(i32) -> i32> { Box::new(|x| x * 2) }
                let async_cl = async |url: &str| fetch(url).await;   // async closure (1.85)
                """),
             UL("Captures by the least powerful mode needed: `&T`, then `&mut T`, then `T`. `move` forces by-value capture.",
                "Edition 2021+: closures capture individual **fields** (disjoint capture), not whole structs.",
                "Non-capturing closures coerce to `fn` pointers.")),
        Card("Iterators",
             CODE("""
                let v = vec![1, 2, 3, 4, 5, 6];
                let evens_sq: Vec<i32> = v.iter()
                    .filter(|&&x| x % 2 == 0)
                    .map(|&x| x * x)
                    .collect();                          // [4, 16, 36]
                let total: i32 = v.iter().sum();
                let (small, big): (Vec<_>, Vec<_>) = v.iter().partition(|&&x| x < 4);
                let words: HashMap<&str, usize> = text.split_whitespace()
                    .fold(HashMap::new(), |mut m, w| { *m.entry(w).or_default() += 1; m });
                for (i, ch) in "héllo".char_indices() { }
                """),
             KV([("iter()", "yields `&T`"), ("iter_mut()", "yields `&mut T`"), ("into_iter()", "yields `T` (consumes); `for x in v`")], tw=.3),
             UL("Adapters are **lazy**: nothing runs until a consumer (`collect`, `sum`, `for`, `count` …) drives them.",
                "Implement `Iterator` by writing a single `fn next(&mut self) -> Option<Self::Item>`; 70+ methods come for free.",
                "Iterator chains compile to tight loops, usually with bounds checks removed. Full method list: sheet 7.")),
        Card("macro_rules! (declarative macros)",
             CODE("""
                #[macro_export]
                macro_rules! hashmap {
                    ($($k:expr => $v:expr),* $(,)?) => {{
                        let mut m = ::std::collections::HashMap::new();
                        $( m.insert($k, $v); )*
                        m
                    }};
                }
                let m = hashmap! { "a" => 1, "b" => 2 };
                """),
             TABLE([
                 ["`item`", "item (fn, struct…)"], ["`block`", "`{ … }`"], ["`stmt`", "statement"],
                 ["`pat` / `pat_param`", "pattern (with/without top-level `|`)"], ["`expr` / `expr_2021`", "expression"],
                 ["`ty`", "type"], ["`ident`", "identifier"], ["`path`", "path `a::b`"], ["`tt`", "single token tree"],
                 ["`meta`", "attribute contents"], ["`lifetime`", "`'a`"], ["`vis`", "visibility (maybe empty)"], ["`literal`", "literal"],
             ], header=["Fragment", "Matches"], widths=[.4, .6], size=.86),
             UL("Repetition: `$( … ),*` zero or more, `+` one or more, `?` optional.",
                "Hygiene: local variables introduced by a macro do not clash with the caller's.",
                "`$crate::path` refers to the defining crate; `#[macro_export]` puts the macro at the crate root.",
                "Macros must be defined before use in textual order (or exported).")),
        Card("Procedural macros (overview)",
             KV([("#[derive(MyTrait)]", "derive macro: generates impls from a struct or enum"),
                 ("#[my_attr(args)]", "attribute macro: rewrites the item it is attached to"),
                 ("my_macro!(…)", "function-like: arbitrary tokens in, tokens out")], tw=.4),
             P("Live in a separate crate with `proc-macro = true`, operate on `proc_macro::TokenStream`, and usually use the `syn` and `quote` crates. See sheet 13.", size=.9)),
        Card("Attributes",
             TABLE([
                 ["`#[derive(…)]`", "generate trait impls"],
                 ["`#[cfg(…)]` / `#[cfg_attr(p, attr)]`", "conditional compilation / conditional attribute"],
                 ["`#[test]` `#[should_panic]` `#[ignore]`", "testing (sheet 13)"],
                 ["`#[inline]` `#[inline(always|never)]` `#[cold]`", "optimization hints"],
                 ["`#[must_use]`", "warn if a return value or type is ignored"],
                 ["`#[deprecated(since, note)]`", "deprecation warning for users"],
                 ["`#[allow]` `#[warn]` `#[deny]` `#[forbid]` `#[expect]`", "lint levels; `expect` warns if the lint never fires (1.81)"],
                 ["`#[repr(…)]`", "data layout"],
                 ["`#[non_exhaustive]`", "reserve the right to add variants or fields"],
                 ["`#[track_caller]`", "panics report the caller's location"],
                 ["`#[doc(…)]`", "`hidden`, `alias = \"…\"`, `cfg(…)`"],
                 ["`#[unsafe(no_mangle)]` `#[unsafe(export_name = …)]` `#[unsafe(link_section = …)]`", "unsafe attributes (Edition 2024 syntax)"],
                 ["`#[target_feature(enable = \"avx2\")]`", "per-function CPU features (allowed on safe fns since 1.86)"],
                 ["`#[unsafe(naked)]`", "naked function with `naked_asm!` (1.88)"],
                 ["`#[diagnostic::on_unimplemented]` `#[diagnostic::do_not_recommend]`", "customize trait-error messages"],
                 ["`#[global_allocator]` `#[panic_handler]`", "runtime hooks (`no_std` and custom allocators)"],
                 ["`#[used]` `#[link(name = …)]` `#[path = …]`", "linkage and module path control"],
             ], header=["Attribute", "Purpose"], widths=[.56, .44], size=.86),
             H("Crate-level (inner) attributes"),
             P("`#![no_std]`  `#![no_main]`  `#![forbid(unsafe_code)]`  `#![deny(missing_docs)]`  `#![doc(html_root_url = …)]`  `#![recursion_limit = \"256\"]`  `#![windows_subsystem = \"windows\"]`  `#![cfg_attr(not(test), no_std)]`", size=.88)),
        Card("Conditional compilation",
             CODE("""
                #[cfg(target_os = "linux")]
                fn platform() -> &'static str { "linux" }
                #[cfg(all(unix, not(target_os = "linux")))]
                fn platform() -> &'static str { "other unix" }
                if cfg!(debug_assertions) { eprintln!("debug build"); }
                cfg_select! {                         // (1.95)
                    windows => { type Handle = RawHandle; }
                    unix    => { type Handle = RawFd; }
                    _       => { compile_error!("unsupported"); }
                }
                """),
             KV([("target_os", "`linux` `macos` `windows` `ios` `android` `freebsd` `none` …"),
                 ("target_family", "`unix` `windows` `wasm` (shorthand: `unix`, `windows`)"),
                 ("target_arch", "`x86_64` `aarch64` `arm` `riscv64` `wasm32` …"),
                 ("target_pointer_width", "`\"32\"` `\"64\"`"), ("target_endian", "`\"little\"` `\"big\"`"),
                 ("target_feature", "`\"sse2\"` `\"neon\"` …"), ("feature = \"x\"", "Cargo features"),
                 ("debug_assertions / test", "debug builds / `cargo test`"),
                 ("panic", "`\"unwind\"` `\"abort\"`"), ("all() any() not()", "combinators")], tw=.38)),
        Card("async / await", future_poll,
             CODE("""
                async fn get(url: &str) -> Result<String, Error> {
                    let resp = client.get(url).send().await?;   // suspension point
                    resp.text().await
                }
                let (a, b) = futures::join!(get("a"), get("b"));  // concurrent
                let fut = async move { compute().await };          // async block
                """),
             UL("Futures are **lazy**: nothing happens until polled. The standard library defines `Future`, `Poll`, `Context`, `Waker` and `Pin` but ships **no executor**. Use a runtime crate.",
                "`async fn` in traits is stable (1.75). For `dyn` use or a `Send` bound on returned futures, crates like `trait-variant` help.",
                "Holding a non-`Send` value (such as `Rc` or a `MutexGuard`) across `.await` makes the future `!Send`.",
                "Do not block inside async code (`thread::sleep`, blocking I/O); use the runtime's async equivalents.")),
        Card("unsafe Rust",
             P("`unsafe` blocks let you do five extra things. You take responsibility for upholding the invariants the compiler can no longer check:"),
             UL("Dereference raw pointers (`*const T`, `*mut T`)",
                "Call `unsafe fn`s (including FFI functions)",
                "Read or write a mutable `static`",
                "Implement an `unsafe trait` (`Send`, `Sync`, `GlobalAlloc` …)",
                "Access fields of a `union`"),
             CODE("""
                let mut x = 5;
                let p = &raw mut x;                  // raw borrow (1.82), safe to create
                unsafe { *p += 1; }
                /// # Safety
                /// `ptr` must be valid for reads of `len` elements.
                unsafe fn sum(ptr: *const u32, len: usize) -> u32 {
                    unsafe { std::slice::from_raw_parts(ptr, len).iter().sum() }
                }
                """),
             UL("Edition 2024: the body of an `unsafe fn` is not implicitly unsafe (`unsafe_op_in_unsafe_fn`); write explicit `unsafe {}` blocks.",
                "Undefined behaviour includes data races, dangling or unaligned dereferences, invalid values (`bool` = 2), aliasing `&mut`, and reading uninitialized memory.",
                "Document `// SAFETY:` reasoning; test with `cargo miri test`.")),
        Card("FFI (calling C, being called by C)",
             CODE("""
                unsafe extern "C" {                     // Edition 2024 syntax
                    fn strlen(s: *const c_char) -> usize;
                    safe fn abs(x: c_int) -> c_int;     // declared safe to call
                }
                let n = unsafe { strlen(c"hello".as_ptr()) };
                #[unsafe(no_mangle)]
                pub extern "C" fn rs_add(a: i32, b: i32) -> i32 { a + b }
                #[repr(C)] pub struct Vec2 { x: f32, y: f32 }
                pub unsafe extern "C" fn log(fmt: *const c_char, mut args: ...) {}  // (1.99)
                """),
             UL("Types: `core::ffi::{c_int, c_char, c_void, CStr}`, `alloc::ffi::CString`, `#[repr(C)]` structs, `Option<extern \"C\" fn()>` for nullable callbacks.",
                "`extern \"C-unwind\"` permits panics/exceptions to cross the boundary; plain `\"C\"` aborts on unwind.",
                "Build integration: `build.rs`, `cc` crate, `bindgen`/`cbindgen`; link with `#[link(name = \"z\")]`.")),
        Card("Inline assembly",
             CODE("""
                use std::arch::asm;
                let x: u64;
                unsafe { asm!("mov {0}, 42", out(reg) x); }
                """),
             P("`asm!` (1.59), `global_asm!`, and `naked_asm!` for naked functions (1.88). Supported on x86, ARM, AArch64, RISC-V, LoongArch, s390x and others. Operands: `in`, `out`, `inout`, `lateout`, `const`, `sym`. `cfg` can be applied to individual template lines {1.93}.", size=.9)),
        Card("Compile-time evaluation",
             UL("`const fn` can use `if`, `match`, loops, `&mut` references, and many std functions marked const-stable.",
                "Const generics: `[T; N]`, `struct Matrix<const R: usize, const C: usize>`.",
                "`const { … }` blocks force evaluation at compile time and work in array repeat expressions.",
                "Evaluation errors (overflow, panics) become compile errors.",
                "Still nightly-only: `generic_const_exprs`, const traits.")),
        Card("Iterator-friendly control: ControlFlow",
             CODE("""
                use std::ops::ControlFlow;
                let r = v.iter().try_for_each(|&x| {
                    if x > 10 { ControlFlow::Break(x) } else { ControlFlow::Continue(()) }
                });
                """),
             P("`try_fold` and `try_for_each` short-circuit on `Err`, `None` or `Break`.", size=.9)),
    ])
