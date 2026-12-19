from .common import *

POSTER = Poster(
    14, "Reference I: Operators, Traits, Formatting & Conversions",
    "Look-up tables: operator traits, the traits every type should consider, the format! mini-language, conversions, sizes and idioms",
    "ref", short="Ref: traits & fmt", slug="ref-traits-fmt", crates="core · alloc · std",
    cards=[
        Card("Operators → traits",
             TABLE([
                 ["`a + b`", "`Add`", "`a += b`", "`AddAssign`"],
                 ["`a - b`", "`Sub`", "`a -= b`", "`SubAssign`"],
                 ["`a * b`", "`Mul`", "`a *= b`", "`MulAssign`"],
                 ["`a / b`", "`Div`", "`a /= b`", "`DivAssign`"],
                 ["`a % b`", "`Rem`", "`a %= b`", "`RemAssign`"],
                 ["`a & b`", "`BitAnd`", "`a &= b`", "`BitAndAssign`"],
                 ["`a | b`", "`BitOr`", "`a |= b`", "`BitOrAssign`"],
                 ["`a ^ b`", "`BitXor`", "`a ^= b`", "`BitXorAssign`"],
                 ["`a << b`", "`Shl`", "`a <<= b`", "`ShlAssign`"],
                 ["`a >> b`", "`Shr`", "`a >>= b`", "`ShrAssign`"],
                 ["`-a`", "`Neg`", "`!a`", "`Not`"],
                 ["`a == b` `!=`", "`PartialEq`", "`<` `>` `<=` `>=`", "`PartialOrd`"],
                 ["`*a`", "`Deref` / `DerefMut`", "`a[i]`", "`Index` / `IndexMut`"],
                 ["`f(x)`", "`Fn*` traits", "`a..b`", "`Range` types"],
                 ["`x?`", "`Try` (unstable)", "`for x in c`", "`IntoIterator`"],
                 ["`x.await`", "`IntoFuture`", "`{}` / `{:?}`", "`Display` / `Debug`"],
                 ["scope end", "`Drop`", "`a = b` (copy)", "`Copy`"],
             ], header=["Syntax", "Trait", "Syntax", "Trait"], widths=[.22, .28, .22, .28]),
             P("`&&`, `||`, `=`, `..` itself, `.` and `as` cannot be overloaded.", size=.88)),
        Card("Traits to consider for every public type",
             TABLE([
                 ["`Debug`", "derive", "almost always; required by `unwrap` messages, `assert_eq!`"],
                 ["`Clone` / `Copy`", "derive", "`Copy` only for small plain data"],
                 ["`PartialEq` / `Eq`", "derive", "equality; `Eq` if no floats"],
                 ["`PartialOrd` / `Ord`", "derive", "sorting, `BTreeMap` keys"],
                 ["`Hash`", "derive", "`HashMap`/`HashSet` keys; consistent with `Eq`"],
                 ["`Default`", "derive", "empty/zero value, `..Default::default()`"],
                 ["`Display`", "manual", "user-facing text; gives `to_string()`"],
                 ["`From` / `TryFrom`", "manual", "conversions; enable `?` error conversion"],
                 ["`AsRef` / `Borrow`", "manual", "cheap views; `Borrow` must preserve `Eq`/`Hash`"],
                 ["`Error`", "manual", "error types (`Debug + Display`)"],
                 ["`Iterator` / `IntoIterator`", "manual", "collections and sequences"],
                 ["`FromStr`", "manual", "`\"…\".parse::<T>()`"],
                 ["`Send` / `Sync`", "auto", "check your type is thread-safe (no `Rc` inside)"],
                 ["`Serialize`/`Deserialize`", "derive (serde)", "ecosystem, not std"],
             ], header=["Trait", "How", "Why"], widths=[.3, .18, .52])),
        Card("Format string syntax",
             CODE("""
                format_spec := [[fill]align][sign]['#']['0'][width]['.' precision][type]
                fill        := any character      align := '<' | '^' | '>'
                sign        := '+' | '-'          width := count
                precision   := count | '*'        count := integer | ident '$' | arg '$'
                type        := '' | '?' | 'x?' | 'X?' | 'x' | 'X' | 'o' | 'b' | 'e' | 'E' | 'p'
                """, lang="text"),
             TABLE([
                 ["`{}` `{:?}` `{:#?}`", "Display, Debug, pretty Debug"],
                 ["`{0}` `{1}` `{name}`", "positional / named argument; `{x}` captures a variable"],
                 ["`{:5}` `{:<5}` `{:^5}` `{:>5}`", "width 5, left / centre / right"],
                 ["`{:*^9}`", "fill `*`, centred, width 9"],
                 ["`{:+}`", "always show sign"],
                 ["`{:05}` `{:08.3}`", "zero-pad; width 8 with 3 decimals"],
                 ["`{:.2}` `{:.*}` `{:.prec$}`", "precision literal / from args / from a variable"],
                 ["`{:width$}` `{:>w$.p$}`", "width from a named argument"],
                 ["`{:x}` `{:X}` `{:#x}`", "hex, upper hex, `0x` prefix"],
                 ["`{:o}` `{:b}` `{:#010b}`", "octal, binary, `0b` prefix padded to 10"],
                 ["`{:e}` `{:E}`", "scientific notation"],
                 ["`{:p}`", "pointer address"],
                 ["`{:x?}`", "Debug with hex integers"],
                 ["`{{` `}}`", "literal braces"],
             ], header=["Spec", "Meaning"], widths=[.42, .58])),
        Card("Formatting examples",
             TABLE([
                 ["`format!(\"{:>6}\", 42)`", "`\"    42\"`"],
                 ["`format!(\"{:<6}|\", \"ab\")`", "`\"ab    |\"`"],
                 ["`format!(\"{:^7}\", \"mid\")`", "`\"  mid  \"`"],
                 ["`format!(\"{:06.2}\", 3.14159)`", "`\"003.14\"`"],
                 ["`format!(\"{:+}\", 5)`", "`\"+5\"`"],
                 ["`format!(\"{:#x}\", 255)`", "`\"0xff\"`"],
                 ["`format!(\"{:#010b}\", 5)`", "`\"0b00000101\"`"],
                 ["`format!(\"{:e}\", 1500.0)`", "`\"1.5e3\"`"],
                 ["`format!(\"{:?}\", \"a\\tb\")`", "`\"a\\tb\"` (quotes included)"],
                 ["`format!(\"{:?}\", Some(1))`", "`\"Some(1)\"`"],
                 ["`format!(\"{:.3}\", 2.0_f64.sqrt())`", "`\"1.414\"`"],
             ], header=["Expression", "Result"], widths=[.62, .38])),
        Card("Conversion cheat sheet",
             TABLE([
                 ["`&str` → `String`", "`s.to_string()` `s.to_owned()` `String::from(s)` `s.into()`"],
                 ["`String` → `&str`", "`&s` `s.as_str()` `&s[..]`"],
                 ["number → `String`", "`n.to_string()` `format!(\"{n}\")`"],
                 ["`&str` → number", "`s.parse::<i32>()?` `i64::from_str_radix(s, 16)?`"],
                 ["`&[u8]` → `&str`", "`std::str::from_utf8(b)?` (lossy: `String::from_utf8_lossy`)"],
                 ["`Vec<u8>` → `String`", "`String::from_utf8(v)?`"],
                 ["`String` → `Vec<u8>`", "`s.into_bytes()`; `&str` → `&[u8]`: `s.as_bytes()`"],
                 ["`char` ↔ `u32`", "`c as u32`; `char::from_u32(n)`; `char::from(b'a')`"],
                 ["digit `char` → number", "`c.to_digit(10)`"],
                 ["int ↔ int", "`u64::from(x)` (lossless) `u8::try_from(y)?` (checked) `y as u8` (truncating)"],
                 ["`&[T]` → `Vec<T>`", "`s.to_vec()`; `Vec<T>` → `&[T]`: `&v` / `v.as_slice()`"],
                 ["`&[T]` → `[T; N]`", "`<[T; N]>::try_from(s)?` / `s.try_into()?`"],
                 ["`Vec<T>` → `Box<[T]>` / `Rc<[T]>`", "`v.into_boxed_slice()` / `Rc::from(v)`"],
                 ["iterator → collection", "`it.collect::<Vec<_>>()` (also `String`, `HashMap`, `Result<Vec<_>, E>`)"],
                 ["`Option<T>` → `Result<T, E>`", "`o.ok_or(e)`; back: `r.ok()`"],
                 ["`&Path` → `&str`", "`p.to_str()` (`Option`) `p.display()` `p.to_string_lossy()`"],
                 ["`OsString` → `String`", "`os.into_string()` (`Result<String, OsString>`)"],
                 ["`&T` → `T`", "`*r` (Copy) `r.clone()` `r.to_owned()`"],
             ], header=["From → to", "How"], widths=[.34, .66])),
        Card("Sizes on a 64-bit target",
             TABLE([
                 ["`()`, `PhantomData<T>`, `[T; 0]`, `!`", "0"],
                 ["`bool`, `u8`, `i8`", "1"],
                 ["`char`, `u32`, `f32`", "4"],
                 ["`usize`, `&T`, `Box<T>`, `Rc<T>`, `Arc<T>`, `fn()`", "8"],
                 ["`Option<&T>`, `Option<Box<T>>`, `Option<NonZeroU64>`", "8 (niche)"],
                 ["`Option<u64>`", "16"],
                 ["`&[T]`, `&str`, `&dyn Trait`, `Box<dyn Trait>`, `Box<[T]>`", "16 (fat)"],
                 ["`Vec<T>`, `String`, `PathBuf`", "24"],
                 ["`u128`, `i128`", "16 (align 16)"],
                 ["`Result<(), Box<dyn Error>>`", "16"],
             ], header=["Type", "Bytes"], widths=[.76, .24]),
             P("Check with `size_of::<T>()`. Enum size = largest variant + discriminant, minus niche savings.", size=.86)),
        Card("Smart pointer & cell matrix",
             TABLE([
                 ["`Box<T>`", "1", "✓", "if T", "if T", "—"],
                 ["`Rc<T>`", "many", "✗", "✗", "✗", "`Rc<RefCell<T>>`"],
                 ["`Arc<T>`", "many", "✗", "if T: S+S", "if T: S+S", "`Arc<Mutex<T>>`"],
                 ["`Cell<T>`", "—", "✓ (copy/swap)", "if T", "✗", "—"],
                 ["`RefCell<T>`", "—", "✓ (runtime)", "if T", "✗", "—"],
                 ["`Mutex<T>`", "—", "✓ (lock)", "if T", "if T: Send", "—"],
                 ["`RwLock<T>`", "—", "✓ (lock)", "if T", "if T: S+S", "—"],
             ], header=["Type", "Owners", "Mutate via &", "Send", "Sync", "Combine as"], widths=[.18, .12, .2, .14, .16, .2], size=.86)),
        Card("Everyday iterator idioms",
             CODE("""
                let total: u32 = items.iter().map(|i| i.qty).sum();
                let names: Vec<&str> = users.iter().map(|u| u.name.as_str()).collect();
                let by_id: HashMap<u64, &User> = users.iter().map(|u| (u.id, u)).collect();
                let maybe = users.iter().find(|u| u.admin);
                let idx = v.iter().position(|&x| x == target);
                let (ok, bad): (Vec<_>, Vec<_>) = results.into_iter().partition(|r| r.is_ok());
                let all: Result<Vec<_>, _> = inputs.iter().map(parse).collect();
                let flat: Vec<i32> = nested.into_iter().flatten().collect();
                let max = v.iter().copied().max().unwrap_or_default();
                let longest = words.iter().max_by_key(|w| w.len());
                for (a, b) in xs.iter().zip(ys.iter()) { }
                for w in v.windows(2) { let (a, b) = (w[0], w[1]); }
                let joined = parts.join(", ");
                let rev: String = s.chars().rev().collect();
                let dedup: Vec<_> = { let mut v = v.clone(); v.sort(); v.dedup(); v };
                """)),
        Card("Clippy lint groups",
             KV([("clippy::correctness", "code that is outright wrong (deny by default)"),
                 ("clippy::suspicious", "probably wrong"),
                 ("clippy::style", "non-idiomatic code"),
                 ("clippy::complexity", "could be simpler"),
                 ("clippy::perf", "could be faster"),
                 ("clippy::pedantic", "strict, opt-in"),
                 ("clippy::restriction", "pick individual lints (e.g. `unwrap_used`)"),
                 ("clippy::nursery", "new, may have false positives")], tw=.36),
             CODE("""
                [lints.clippy]          # Cargo.toml
                pedantic = { level = "warn", priority = -1 }
                unwrap_used = "deny"
                """, lang="toml")),
        Card("Naming conventions (RFC 430)",
             TABLE([
                 ["Crates, modules, functions, variables, methods", "`snake_case`"],
                 ["Types, traits, enum variants", "`UpperCamelCase`"],
                 ["Constants and statics", "`SCREAMING_SNAKE_CASE`"],
                 ["Lifetimes", "short lowercase: `'a`, `'de`, `'src`"],
                 ["Type parameters", "concise `UpperCamelCase`: `T`, `K`, `V`, `E`"],
                 ["Conversions", "`as_` (cheap, borrowed), `to_` (expensive), `into_` (consuming)"],
                 ["Getters", "`name()` not `get_name()`; `_mut` suffix for `&mut`"],
                 ["Iterators", "`iter()`, `iter_mut()`, `into_iter()`"],
                 ["Fallible/unchecked variants", "`try_…`, `checked_…`, `…_unchecked`"],
             ], header=["Item", "Convention"], widths=[.46, .54])),
    ])
