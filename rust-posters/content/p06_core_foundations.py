from .common import *

conv = DIAGRAM(
    300,
    nodes={
        "opt": dict(x=.02, y=.30, w=.26, h=.40, style="accent", label="Option<T>\nSome(T) | None", mono=True),
        "res": dict(x=.72, y=.30, w=.26, h=.40, style="dark", label="Result<T, E>\nOk(T) | Err(E)", mono=True),
        "val": dict(x=.37, y=.02, w=.26, h=.24, style="tint", label="T", mono=True),
        "oe": dict(x=.37, y=.74, w=.26, h=.24, style="tint", label="Option<E>", mono=True),
    },
    edges=[("opt", "res", "ok_or(e) / ok_or_else(f)", {"start": (1, .35), "end": (0, .35), "side": 1}),
           ("res", "opt", ".ok()", {"start": (0, .65), "end": (1, .65), "side": -1}),
           ("opt", "val", "unwrap_or · ?", {"start": (.5, 0), "end": (0, .5), "at": (.16, .13)}),
           ("res", "val", "unwrap_or · ?", {"start": (.5, 0), "end": (1, .5), "at": (.84, .13)}),
           ("res", "oe", ".err()", {"start": (.5, 1), "end": (1, .5), "at": (.80, .87)})],
)

POSTER = Poster(
    6, "core I: Traits, Memory, Pointers, Option & Result",
    "The dependency-free foundation crate: marker and operator traits, comparison, conversion, mem, ptr, and the two most important enums",
    "core", short="core I", slug="core-foundations", crates="core::*  (also std::*)",
    cards=[
        Card("About the core crate",
             P("`core` is the platform-agnostic heart of the standard library. It has **no dependencies, no heap and no OS**. It defines primitive-type methods, the fundamental traits, `Option`/`Result`, iterators, formatting, atomics and the async building blocks."),
             UL("Every item is re-exported by `std` at the same path: `core::mem::swap` *is* `std::mem::swap`.",
                "Used directly by `#![no_std]` crates: firmware, kernels, bootloaders, wasm, and libraries that want maximum portability.",
                "Expects a few symbols from the environment: `memcpy`, `memmove`, `memset`, `memcmp`, `strlen` (provided by `compiler_builtins`) and a `#[panic_handler]`."),
             CODE("""
                #![no_std]
                #![no_main]
                use core::panic::PanicInfo;
                #[panic_handler]
                fn panic(_info: &PanicInfo) -> ! { loop {} }
                """)),
        Card("core::marker", Tag("marker"),
             KV([("Copy", "duplicate by bitwise copy"), ("Send", "transferable across threads (auto)"),
                 ("Sync", "shareable across threads via `&T` (auto)"), ("Sized", "statically known size (implicit bound)"),
                 ("Unpin", "may move even when pinned (auto)"), ("PhantomData<T>", "zero-sized: act as if owning/using `T`"),
                 ("PhantomPinned", "makes a type `!Unpin`")], tw=.36),
             P("Unstable: `Freeze`, `Tuple`, `Unsize`, `CoercePointee` (derive for smart pointers).", size=.85)),
        Card("core::ops: operator traits", Tag("ops"),
             TABLE([
                 ["`Add` `Sub` `Mul` `Div` `Rem` `Neg`", "`+ - * / %` and unary `-`"],
                 ["`Not` `BitAnd` `BitOr` `BitXor` `Shl` `Shr`", "`! & | ^ << >>`"],
                 ["`AddAssign` … `ShrAssign`", "`+=` … `>>=`"],
                 ["`Index` / `IndexMut`", "`a[i]` (read / write)"],
                 ["`Deref` / `DerefMut`", "`*x`, auto-deref and deref coercion"],
                 ["`Drop`", "destructor"],
                 ["`Fn` `FnMut` `FnOnce`", "call operator `f()`"],
                 ["`AsyncFn` `AsyncFnMut` `AsyncFnOnce`", "async closures (1.85)"],
                 ["`RangeBounds`, `Bound`", "generic range arguments"],
                 ["`ControlFlow<B, C>`", "`Continue(C)` / `Break(B)` for early exit"],
                 ["`CoerceUnsized`, `DispatchFromDyn`, `Try`, `Coroutine`", "unstable"],
             ], header=["Trait", "Operator / role"], widths=[.56, .44]),
             CODE("""
                #[derive(Clone, Copy, Debug, PartialEq)]
                struct V2 { x: f64, y: f64 }
                impl core::ops::Add for V2 {
                    type Output = V2;
                    fn add(self, o: V2) -> V2 { V2 { x: self.x + o.x, y: self.y + o.y } }
                }
                """)),
        Card("core::cmp", Tag("cmp"),
             KV([("PartialEq / Eq", "`==` `!=`; `Eq` = total equivalence (reflexive)"),
                 ("PartialOrd / Ord", "`<` `<=` `>` `>=`; `Ord` = total order, `cmp() -> Ordering`"),
                 ("Ordering", "`Less` `Equal` `Greater`; `.then(o)`, `.then_with(f)`, `.reverse()`, `.is_lt()`"),
                 ("Reverse<T>", "invert ordering: `sort_by_key(|x| Reverse(x.score))`"),
                 ("min / max", "`cmp::min(a, b)`; also `min_by`, `max_by_key`, `minmax` (unstable)"),
                 ("clamp", "`x.clamp(lo, hi)` for any `Ord`")], tw=.34),
             P("Floats are only `PartialOrd` because of NaN. Use `f64::total_cmp` to sort them.", size=.9)),
        Card("core::convert", Tag("convert"),
             KV([("From<T> / Into<U>", "infallible, value-to-value; implement `From`, get `Into` free"),
                 ("TryFrom<T> / TryInto<U>", "fallible; `type Error`; `u8::try_from(300_i32)` is `Err`"),
                 ("AsRef<T> / AsMut<T>", "cheap reference-to-reference conversion: `fn open<P: AsRef<Path>>(p: P)`"),
                 ("Infallible", "error type that cannot exist; alias for `!` {1.100}"),
                 ("identity", "`fn identity<T>(x: T) -> T`"),
                 ("FloatToInt", "sealed helper behind `f64::to_int_unchecked`")], tw=.38),
             CODE("""
                impl From<io::Error> for MyError {
                    fn from(e: io::Error) -> Self { MyError::Io(e) }
                }
                let n: i64 = 5_i32.into();
                let b: u8 = 300_u16.try_into().unwrap_or(u8::MAX);
                """)),
        Card("Clone, Default, Borrow & Any", Tag("clone · default · borrow · any"),
             KV([("Clone::clone / clone_from", "explicit duplicate; `clone_from` can reuse allocations"),
                 ("Default::default()", "zero/empty value; `#[derive(Default)]`, `..Default::default()`"),
                 ("Borrow<T> / BorrowMut<T>", "borrow as an equivalent type with the same `Eq`/`Hash`/`Ord` (`String: Borrow<str>`). Powers `map.get(\"key\")`"),
                 ("Any", "runtime type info for `'static` types: `downcast_ref::<T>()`, `is::<T>()`"),
                 ("TypeId", "`TypeId::of::<T>()`, unique per type"),
                 ("type_name / type_name_of_val", "debug-only type name string")], tw=.4)),
        Card("core::mem", Tag("mem"),
             TABLE([
                 ["`size_of::<T>()` `align_of::<T>()`", "layout queries (in the prelude since 1.80)"],
                 ["`size_of_val(&v)` `align_of_val(&v)`", "for DSTs such as slices and trait objects"],
                 ["`size_of_val_raw` `align_of_val_raw` {1.99}", "same, from a raw pointer (unsafe)"],
                 ["`swap(&mut a, &mut b)`", "exchange two values"],
                 ["`replace(&mut d, v) -> T`", "put `v` in, get the old value"],
                 ["`take(&mut d) -> T`", "replace with `Default::default()`"],
                 ["`drop(v)`", "drop now (any value)"],
                 ["`forget(v)`", "leak: never run the destructor"],
                 ["`ManuallyDrop<T>`", "wrapper that suppresses automatic drop"],
                 ["`MaybeUninit<T>`", "possibly uninitialized memory: `write`, `assume_init`, `uninit_array`"],
                 ["`DropGuard<T, F>` {1.100}", "run a closure when dropped; `dismiss()` cancels it"],
                 ["`discriminant(&e)`", "compare enum variants, ignoring data"],
                 ["`needs_drop::<T>()`", "does `T` have drop glue?"],
                 ["`offset_of!(T, f)`", "byte offset of a field (1.77)"],
                 ["`transmute::<A, B>(a)`", "reinterpret bits (unsafe; sizes must match)"],
                 ["`zeroed()` / `conjure_zst()` {1.100}", "all-zero value / make a ZST (unsafe)"],
             ], header=["Item", "Purpose"], widths=[.5, .5])),
        Card("core::ptr & raw pointers", Tag("ptr"),
             TABLE([
                 ["`NonNull<T>`", "non-null, covariant `*mut T`; niche makes `Option<NonNull<T>>` pointer-sized"],
                 ["`null()` `null_mut()` `dangling()`", "special pointers"],
                 ["`read` `write` `read_unaligned` `read_volatile`", "raw loads and stores (unsafe)"],
                 ["`copy` `copy_nonoverlapping` `swap` `write_bytes`", "`memmove`, `memcpy`, swap, `memset`"],
                 ["`drop_in_place(p)`", "run the destructor without freeing"],
                 ["`addr_of!` / `&raw const x`", "create a raw pointer without an intermediate reference"],
                 ["`eq` `addr_eq` `hash`", "pointer identity (addr_eq ignores metadata)"],
                 ["`slice_from_raw_parts(p, n)`", "build a `*const [T]`"],
                 ["`.add(n)` `.offset(n)` `.byte_add(n)` `.cast::<U>()`", "pointer arithmetic and casts"],
                 ["`.as_ref()` `.as_mut()` `.as_ref_unchecked()` {1.95}", "pointer → reference (unsafe)"],
                 ["`.addr()` `.with_addr()` `.map_addr()` `.expose_provenance()`", "strict-provenance APIs (1.84)"],
                 ["`without_provenance(a)` `with_exposed_provenance(a)`", "integer → pointer"],
             ], header=["Item", "Purpose"], widths=[.52, .48]),
             NOTE("A pointer is more than an address: it carries *provenance* (what allocation it may access). Use the provenance APIs instead of `usize as *const T` round-trips.", label="Provenance", kind="unsafe")),
        Card("Option<T>", Tag("option"),
             TABLE([
                 ["Query", "`is_some` `is_none` `is_some_and(f)` `is_none_or(f)`"],
                 ["Extract", "`unwrap` `expect(msg)` `unwrap_or(v)` `unwrap_or_else(f)` `unwrap_or_default` `unwrap_unchecked`"],
                 ["Transform", "`map` `map_or(d, f)` `map_or_else(df, f)` `inspect` `filter(p)` `flatten` `zip` `unzip`"],
                 ["Chain", "`and(o)` `and_then(f)` `or(o)` `or_else(f)` `xor(o)`"],
                 ["To Result", "`ok_or(e)` `ok_or_else(f)` `transpose`"],
                 ["References", "`as_ref` `as_mut` `as_deref` `as_deref_mut` `copied` `cloned` `as_slice`"],
                 ["Mutate in place", "`take` `take_if(p)` `replace(v)` `insert(v)` `get_or_insert(v)` `get_or_insert_with(f)` `get_or_insert_default`"],
                 ["Iterate", "`iter` `iter_mut` `into_iter`; `Option` is a 0-or-1 element collection"],
             ], header=["Group", "Methods"], widths=[.22, .78]),
             CODE("""
                let port: u16 = env_port.as_deref()
                    .and_then(|s| s.parse().ok())
                    .unwrap_or(8080);
                if let Some(user) = users.get(id) && user.active { … }
                """)),
        Card("Result<T, E>", Tag("result"),
             TABLE([
                 ["Query", "`is_ok` `is_err` `is_ok_and(f)` `is_err_and(f)`"],
                 ["Extract", "`unwrap` `expect` `unwrap_err` `expect_err` `unwrap_or` `unwrap_or_else` `unwrap_or_default` `into_ok` (unstable)"],
                 ["Transform", "`map` `map_err` `map_or` `map_or_else` `inspect` `inspect_err` `flatten`"],
                 ["Chain", "`and` `and_then` `or` `or_else`"],
                 ["To Option", "`ok()` `err()` `transpose`"],
                 ["References", "`as_ref` `as_mut` `as_deref` `copied` `cloned`"],
                 ["Iterate", "`iter` `iter_mut`; collect `Iterator<Item = Result<T, E>>` into `Result<Vec<T>, E>`"],
             ], header=["Group", "Methods"], widths=[.22, .78]),
             CODE("""
                let nums: Result<Vec<i32>, _> =
                    ["1", "2", "x"].iter().map(|s| s.parse::<i32>()).collect();
                let n = s.parse::<u32>()
                    .map_err(|e| AppError::Parse(e.to_string()))?;
                """),
             P("`Result` is `#[must_use]`: ignoring one warns. Explicitly discard with `let _ = r;`.", size=.85)),
        Card("Moving between Option, Result and values", conv,
             P("`?` works on both, but only within a function of the same family. `Option<Result<T, E>>` ↔ `Result<Option<T>, E>` via `transpose`.", size=.9)),
        Card("core::hint", Tag("hint"),
             KV([("black_box(x)", "opaque to the optimizer; benchmarks (1.66)"),
                 ("spin_loop()", "CPU pause/yield in busy-wait loops"),
                 ("unreachable_unchecked()", "UB if reached; lets the optimizer drop branches (unsafe)"),
                 ("assert_unchecked(cond)", "promise `cond` holds (unsafe, 1.81)"),
                 ("cold_path()", "mark the current branch unlikely {1.95}"),
                 ("select_unpredictable(c, a, b)", "branchless select hint (1.88)")], tw=.42)),
        Card("core::error & core::panic", Tag("error · panic"),
             KV([("Error", "`Debug + Display`; `source()` returns the cause; in `core` since 1.81, usable in `no_std`"),
                 ("PanicInfo", "argument of `#[panic_handler]`: `message()`, `location()`"),
                 ("Location", "file/line/column; `Location::caller()` under `#[track_caller]`"),
                 ("panic!", "format and panic; `unreachable!`, `todo!`, `unimplemented!` are variants"),
                 ("UnwindSafe / RefUnwindSafe", "markers for `catch_unwind` (std)")], tw=.36)),
        Card("core::default + derive tips",
             CODE("""
                #[derive(Default)]
                enum Mode { #[default] Fast, Safe }
                #[derive(Default)]
                struct Opts { retries: u8, verbose: bool, mode: Mode }
                let o = Opts { retries: 3, ..Default::default() };
                """)),
        Card("Deref coercion",
             P("If `T: Deref<Target = U>`, then `&T` coerces to `&U` automatically, repeatedly:"),
             UL("`&String` → `&str`, `&Vec<T>` → `&[T]`, `&Box<T>` → `&T`, `&Rc<T>` → `&T`, `&Arc<T>` → `&T`",
                "Method calls look through `Deref` too: `rc_string.len()`.",
                "Implement `Deref` only for smart-pointer-like types, not to emulate inheritance.")),
    ])
