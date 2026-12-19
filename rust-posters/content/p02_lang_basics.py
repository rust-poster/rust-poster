from .common import *

POSTER = Poster(
    2, "Language I: Syntax, Types & Control Flow",
    "Variables, primitive and compound types, literals, operators, expressions, control flow, functions and modules",
    "lang", short="Syntax & types", slug="syntax-types", crates="the core language",
    cards=[
        Card("Variables & bindings",
             CODE("""
                let x = 5;              // immutable by default
                let mut y = 10;         // mutable binding
                y += x;
                let x = x * 2;          // shadowing: a new binding
                let (a, mut b) = (1, 2);    // destructuring
                let n: u64 = 42;        // explicit type
                let z;                  // declare now…
                z = compute();          // …initialize once later
                let Some(v) = opt else { return };  // let-else
                """),
             UL("Immutability is the default; `mut` is a property of the *binding*.",
                "Shadowing can change the type: `let s = s.len();`",
                "Unused variables warn; prefix with `_` to silence (`_tmp`). `let _ = expr;` binds nothing: a temporary is dropped at once.",
                "Every variable must be definitely initialized before use; the compiler checks this.")),
        Card("Constants and statics",
             CODE("""
                const MAX_POINTS: u32 = 100_000;     // inlined, no address
                static GREETING: &str = "hi";        // one fixed address, 'static
                static COUNTER: AtomicUsize = AtomicUsize::new(0);
                static mut LEGACY: i32 = 0;          // access needs unsafe
                const fn square(x: u32) -> u32 { x * x }
                const AREA: u32 = square(12);        // evaluated at compile time
                let arr = [const { Vec::<u8>::new() }; 4];  // inline const
                """),
             KV([("const", "Compile-time value, copied into each use site. Type annotation required."),
                 ("static", "Single memory location for the whole program; must be `Sync`. Interior mutability through atomics, `Mutex` and `OnceLock`."),
                 ("static mut", "Every access is `unsafe`. Edition 2024 denies taking references to it (`static_mut_refs`); prefer atomics or `&raw mut`."),
                 ("const fn", "Callable in const contexts; supports loops, `if`, `match`, and `&mut` (1.83)."),
                 ("const { … }", "Inline const block (1.79): forces compile-time evaluation.")], tw=.26)),
        Card("Scalar types",
             TABLE([
                 ["`i8` `i16` `i32` `i64` `i128`", "signed two's complement", "`i32` is the default integer"],
                 ["`u8` `u16` `u32` `u64` `u128`", "unsigned", "`u8` is a byte"],
                 ["`isize` `usize`", "pointer-sized", "indexing and lengths use `usize`"],
                 ["`f32` `f64`", "IEEE-754 binary32/64", "`f64` is the default float"],
                 ["`bool`", "`true` / `false`, 1 byte", "only 0 or 1 is valid"],
                 ["`char`", "Unicode scalar value, 4 bytes", "`'a'` `'ß'` `'λ'`; not a byte"],
                 ["`()`", "unit: the empty tuple, 0 bytes", "returned by statement-like fns"],
                 ["`!`", "never type, uninhabited {1.100}", "type of `panic!()`, `loop {}`, `return`"],
             ], header=["Type", "Meaning", "Notes"], widths=[.36, .34, .30]),
             P("`f16` and `f128` exist on nightly. Integer sizes are fixed on every platform except `isize`/`usize`.", size=.85)),
        Card("Literals",
             KV([("98_222  1_000_000", "decimal, `_` separators allowed anywhere"),
                 ("0xff  0o77  0b1111_0000", "hex, octal, binary"),
                 ("57u8  10_i64  3usize", "type suffix"),
                 ("1e6  2.5E-3  1.0f32", "floats need a digit before `.`; `1.` is valid too"),
                 ("b'A'", "byte literal: `u8`"),
                 ("'x'  '\\n'  '\\u{1F980}'", "char literal with escapes"),
                 ("\"hi\\tthere\"", "string literal: `&'static str`"),
                 ("r\"C:\\path\"  r#\"say \"hi\"\"#", "raw strings: no escapes"),
                 ("b\"bytes\"  br\"raw\"", "byte string: `&'static [u8; N]`"),
                 ("c\"hello\"  cr\"…\"", "C string: `&'static CStr`, NUL-terminated (1.77)"),
                 ("true  false", "`bool`"),
                 ("[1, 2, 3]  [0u8; 64]", "array, repeat expression"),
                 ("(1, \"a\")  (5,)  ()", "tuple, 1-tuple (comma!), unit"),
             ], tw=.48),
             P("Escapes: `\\n \\r \\t \\\\ \\0 \\' \\\" \\x7F \\u{…}`. A `\\` at line end inside a string skips the newline and the leading whitespace on the next line.", size=.85)),
        Card("Compound & pointer types",
             TABLE([
                 ["`(T, U, …)`", "Tuple: fixed size, mixed types; access `t.0`, `t.1`"],
                 ["`[T; N]`", "Array: N known at compile time, stored inline"],
                 ["`[T]`", "Slice: dynamically sized; used behind a pointer (`&[T]`, `Box<[T]>`)"],
                 ["`str`", "UTF-8 string slice (DST); usually `&str`"],
                 ["`&T` / `&mut T`", "Shared / exclusive reference; never null, always aligned and valid"],
                 ["`*const T` / `*mut T`", "Raw pointers: may be null or dangling; deref needs `unsafe`"],
                 ["`fn(i32) -> i32`", "Function pointer (no captured state)"],
                 ["`dyn Trait`", "Trait object (DST); `&dyn Trait`, `Box<dyn Trait>`"],
                 ["`impl Trait`", "Opaque type in argument or return position"],
             ], header=["Type", "Description"], widths=[.32, .68])),
        Card("Integer overflow & casting",
             UL("Debug builds **panic** on overflow; release builds **wrap** unless `overflow-checks = true`.",
                "Be explicit when it matters:"),
             KV([("checked_add", "`Option<T>`: `None` on overflow"),
                 ("wrapping_add", "modular arithmetic"),
                 ("saturating_add", "clamps at `MIN`/`MAX`"),
                 ("overflowing_add", "`(T, bool)`"),
                 ("Wrapping<T> / Saturating<T>", "newtypes whose operators wrap/saturate")], tw=.45),
             H("`as` casts"),
             UL("int → narrower int: truncates bits. `300_i32 as u8 == 44`",
                "signed ↔ unsigned (same width): reinterprets bits. `-1_i8 as u8 == 255`",
                "float → int: rounds toward zero and **saturates**; NaN → 0",
                "int → float: nearest representable value",
                "`u8 as char` is fine; any other int → `char` needs `char::from_u32`",
                "Prefer lossless `From`/`Into` and checked `TryFrom`/`TryInto` over `as`.")),
        Card("Operators & precedence (high → low)",
             TABLE([
                 ["Paths, method calls, field access", "`a::b` `x.f()` `x.f`", "left"],
                 ["Function call, indexing", "`f()` `a[i]`", "left"],
                 ["`?`", "`res?`", "—"],
                 ["Unary", "`-x` `!x` `*x` `&x` `&mut x`", "—"],
                 ["`as`", "`x as u32`", "left"],
                 ["Multiplicative", "`*` `/` `%`", "left"],
                 ["Additive", "`+` `-`", "left"],
                 ["Shift", "`<<` `>>`", "left"],
                 ["Bitwise AND", "`&`", "left"],
                 ["Bitwise XOR", "`^`", "left"],
                 ["Bitwise OR", "`|`", "left"],
                 ["Comparison", "`==` `!=` `<` `>` `<=` `>=`", "need parens"],
                 ["Logical AND", "`&&` (short-circuit)", "left"],
                 ["Logical OR", "`||` (short-circuit)", "left"],
                 ["Ranges", "`..` `..=`", "need parens"],
                 ["Assignment / compound", "`=` `+=` `-=` `*=` `<<=` …", "right"],
                 ["`return` `break` closures", "`|x| x + 1`", "—"],
             ], header=["Operator", "Example", "Assoc."], widths=[.4, .42, .18]),
             P("`!` is both logical and bitwise NOT; `^` is XOR, not power (use `pow`). No `++`/`--`; there is no ternary operator because `if` is an expression.", size=.85)),
        Card("Expressions, statements & blocks",
             CODE("""
                let y = {
                    let x = 3;
                    x + 1            // no semicolon: the block's value
                };                   // y == 4
                let parity = if n % 2 == 0 { "even" } else { "odd" };
                let r = loop { if done() { break 42; } };  // loop yields a value
                fn unit() {}         // returns ()
                """),
             UL("Almost everything is an expression: blocks, `if`, `match`, `loop`.",
                "A trailing `;` turns an expression into a statement, so the block's value becomes `()`.",
                "Statements: `let`, items (`fn`, `struct` …), and expression statements.")),
        Card("Control flow",
             CODE("""
                if x < 0 { neg() } else if x == 0 { zero() } else { pos() }

                while n > 0 { n -= 1; }
                for i in 0..10 { }              // 0 to 9
                for i in (0..=10).rev().step_by(2) { }
                for (i, v) in v.iter().enumerate() { }

                'outer: for x in 0.. {
                    for y in 0.. {
                        if x * y > 100 { break 'outer; }
                        if y > x { continue 'outer; }
                    }
                }
                let v = 'blk: {                 // labeled block (1.65)
                    if cond { break 'blk 1; }
                    2
                };
                """),
             P("`for` works on anything implementing `IntoIterator`: ranges, collections, `&v`, `&mut v`, iterators.", size=.9)),
        Card("match, if let, while let, let chains",
             CODE("""
                match code {
                    0 => println!("ok"),
                    1 | 2 => println!("warn"),
                    3..=9 => println!("error"),
                    n if n < 0 => println!("bad {n}"),
                    _ => {}                      // exhaustive!
                }
                if let Some(x) = maybe { use_it(x); } else { none(); }
                while let Some(top) = stack.pop() { visit(top); }

                // let chains (Edition 2024, 1.88)
                if let Some(u) = user && u.active && let Ok(p) = u.plan() {
                    bill(p);
                }
                let ok = matches!(c, 'a'..='z' | '0'..='9');
                """),
             P("Full pattern syntax is on sheet 4.", size=.85)),
        Card("Functions",
             CODE("""
                fn add(a: i32, b: i32) -> i32 { a + b }   // last expr returns
                fn early(x: i32) -> i32 { if x < 0 { return 0; } x }
                fn forever() -> ! { loop {} }             // diverging
                fn largest<T: PartialOrd + Copy>(xs: &[T]) -> T { … }
                fn print_all(items: &[impl Display]) { … }
                const fn kib(n: usize) -> usize { n * 1024 }
                async fn fetch(url: &str) -> String { … }
                unsafe fn raw(p: *const u8) -> u8 { unsafe { *p } }
                extern "C" fn callback(x: i32) -> i32 { x }
                """),
             UL("Parameter and return types are always explicit; only local inference.",
                "No overloading, default arguments or varargs (except C-variadic FFI {1.99}).",
                "Parameters are patterns: `fn dist((x, y): (f64, f64)) -> f64`.",
                "Nested functions are allowed, but they cannot capture locals (use closures).")),
        Card("Modules, paths & visibility",
             CODE("""
                mod net {                       // inline module
                    pub mod tcp { pub fn connect() {} }
                    pub(crate) fn helper() {}   // visible crate-wide
                    fn private() {}             // visible in net and children
                }
                mod storage;                    // loads storage.rs or storage/mod.rs

                use std::collections::{HashMap, hash_map::Entry};
                use std::io::{self, Read as _};  // import trait for methods only
                use crate::net::tcp::connect;   // absolute from crate root
                use super::sibling;             // parent module
                pub use self::net::tcp;         // re-export
                use std::fmt::Result as FmtResult;
                """),
             KV([("pub", "visible wherever the parent is"),
                 ("pub(crate)", "anywhere in this crate"),
                 ("pub(super)", "parent module"),
                 ("pub(in path)", "a given ancestor module"),
                 ("(none)", "current module and its descendants")], tw=.32),
             P("Struct fields are private by default even when the struct is `pub`. Enum variants are as public as the enum.", size=.85)),
        Card("Items",
             KV([("fn", "function"), ("struct / enum / union", "type definitions"),
                 ("trait / impl", "interfaces and implementations"), ("type", "type alias: `type Res<T> = Result<T, Error>;`"),
                 ("const / static", "global values"), ("mod / use", "modules and imports"),
                 ("extern crate", "link a crate (mostly `extern crate alloc;`)"),
                 ("unsafe extern \"C\" { … }", "foreign declarations (Edition 2024 syntax)"),
                 ("macro_rules!", "declarative macro"),
             ], tw=.42),
             P("Items can be declared in any order and inside function bodies.", size=.85)),
        Card("Strings at a glance",
             CODE("""
                let s: &str = "héllo";            // borrowed UTF-8 slice
                let mut o: String = s.to_owned();  // owned, growable
                o.push_str(" world");
                let first = &o[0..1];             // byte range: must hit char boundaries
                for c in s.chars() { }            // Unicode scalar values
                s.len();                          // 6 bytes, 5 chars
                let t = format!("{s}-{}", 42);
                """),
             UL("Strings are always valid UTF-8. You cannot index with `s[i]`; slicing panics if a bound is not on a char boundary.",
                "Use `&str` for parameters; `String` when you need ownership.",
                "Other string types: `OsStr`/`OsString` (platform), `CStr`/`CString` (FFI), `Path` (file paths).")),
        Card("Ranges",
             KV([("a..b", "half-open `[a, b)`"), ("a..=b", "inclusive `[a, b]`"), ("a..", "from a, unbounded"),
                 ("..b  ..=b", "up to b"), ("..", "full range (`&v[..]`)")], tw=.3),
             P("Range expressions still produce the legacy `core::ops` range types. The new `Copy`-able `core::range::{Range, RangeInclusive, RangeFrom}` types {1.96} implement `IntoIterator`, and a future edition will switch the syntax to them.", size=.9)),
        Card("Type inference & annotations",
             CODE("""
                let v: Vec<i32> = Vec::new();
                let v = Vec::<i32>::new();               // turbofish
                let nums: Vec<_> = it.collect();         // infer the element type
                let total = it.sum::<u64>();
                let n = "42".parse::<i32>()?;
                let p: [u8; _] = [1, 2, 3];              // `_` for array length (1.89)
                """),
             P("Inference is local to a function body. Signatures, `const` and `static` items are always annotated.", size=.9)),
        Card("The never type `!`  {1.100}",
             P("`!` is the type of expressions that never produce a value: `panic!()`, `loop {}` without `break`, `return`, `break`, `continue`, `std::process::exit()`. It coerces to every type, which is why `let x: u32 = match o { Some(v) => v, None => return };` type-checks."),
             UL("Stable in all positions since 1.100: `Result<T, !>`, `fn f() -> Result<(), !>`.",
                "`std::convert::Infallible` is now an alias for `!`.",
                "Edition 2024 already used `!` as the fallback type for unconstrained never-typed expressions; 1.100 extends this to all editions.")),
        Card("Comments & documentation",
             CODE("""
                // line comment          /* block comment, /* nests */ */
                /// Doc comment for the next item (Markdown)
                /// ```
                /// assert_eq!(my_crate::add(2, 2), 4);   // runs as a doctest
                /// ```
                //! Inner doc comment: documents the enclosing module/crate
                #[doc = "Equivalent attribute form"]
                """)),
    ])
