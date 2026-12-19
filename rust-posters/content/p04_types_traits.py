from .common import *

vtable = DIAGRAM(
    300,
    nodes={
        "fat_d": dict(x=.02, y=.30, w=.16, h=.24, style="dark", label="data", mono=True),
        "fat_v": dict(x=.18, y=.30, w=.16, h=.24, style="dark", label="vtable", mono=True),
        "obj": dict(x=.44, y=.04, w=.36, h=.30, style="code", label="Circle { r: 2.0 }", mono=True),
        "vt": dict(x=.44, y=.46, w=.54, h=.50, style="tint", align="start",
                   label="vtable for <Circle as Shape>\ndrop_in_place · size · align\nShape::area  → Circle::area\nShape::name  → Circle::name", mono=True),
    },
    edges=[("fat_d", "obj", None, {"start": (.5, 0), "end": (0, .4)}),
           ("fat_v", "vt", None, {"start": (1, .6), "end": (0, .3)})],
    labels=[(.02, .64, "&dyn Shape  (16 bytes)", {"font": "mono-b", "color": "#231f1c"})],
)

fn_traits = DIAGRAM(
    250,
    nodes={
        "once": dict(x=.01, y=.08, w=.28, h=.84, fs=.92, style="tint", label="FnOnce\ncall(self)\nmay consume captures\ncallable at least once"),
        "mut": dict(x=.36, y=.08, w=.28, h=.84, fs=.92, style="outline", label="FnMut\ncall(&mut self)\nmay mutate captures\ncallable many times"),
        "fn": dict(x=.71, y=.08, w=.28, h=.84, fs=.92, style="accent", label="Fn\ncall(&self)\nreads captures only\nshareable, concurrent"),
    },
    edges=[("fn", "mut", "is a"), ("mut", "once", "is a")],
)

POSTER = Poster(
    4, "Language III: Structs, Enums, Patterns, Traits & Generics",
    "Defining types, matching on them, and abstracting over them with traits, generics and trait objects",
    "lang", short="Types & traits", slug="types-traits", crates="the core language",
    cards=[
        Card("Structs",
             CODE("""
                #[derive(Debug, Clone, PartialEq, Default)]
                pub struct User { pub name: String, age: u32, active: bool }
                struct Meters(f64);                 // tuple struct / newtype
                struct Marker;                      // unit struct (zero-sized)

                let name = String::from("ann");
                let u = User { name, age: 30, active: true };   // field init shorthand
                let u2 = User { age: 31, ..u.clone() };         // struct update syntax
                let User { name, .. } = u;                       // destructure
                let m = Meters(5.0); let Meters(raw) = m;
                """),
             UL("Fields are private by default; `pub` per field.",
                "Struct update `..base` moves non-`Copy` fields out of `base`.")),
        Card("Methods & associated items",
             CODE("""
                impl User {
                    pub const MAX_AGE: u32 = 150;           // associated const
                    pub fn new(name: &str) -> Self {         // associated fn (no self)
                        Self { name: name.into(), age: 0, active: true }
                    }
                    fn greet(&self) -> String { format!("hi {}", self.name) }
                    fn birthday(&mut self) { self.age += 1; }
                    fn into_name(self) -> String { self.name }   // consumes
                }
                let mut u = User::new("bo");
                u.birthday();               // auto-ref: (&mut u).birthday()
                User::greet(&u);            // fully qualified call
                """),
             KV([("self", "`self: Self`, takes ownership"), ("&self", "`self: &Self`, shared borrow"),
                 ("&mut self", "`self: &mut Self`, exclusive borrow"),
                 ("self: Box<Self>", "also `Rc<Self>`, `Arc<Self>`, `Pin<&mut Self>`")], tw=.34),
             P("Multiple `impl` blocks per type are allowed. Method calls auto-reference and auto-dereference the receiver.", size=.9)),
        Card("Enums (sum types)",
             CODE("""
                enum Shape {
                    Circle { r: f64 },
                    Rect(f64, f64),
                    Empty,
                }
                impl Shape {
                    fn area(&self) -> f64 {
                        match self {
                            Shape::Circle { r } => std::f64::consts::PI * r * r,
                            Shape::Rect(w, h) => w * h,
                            Shape::Empty => 0.0,
                        }
                    }
                }
                #[repr(u8)]
                enum Level { Low = 1, Mid = 5, High = 10 }
                let n = Level::Mid as u8;           // 5
                """),
             UL("`Option<T>` = `Some(T) | None`; `Result<T, E>` = `Ok(T) | Err(E)`.",
                "Size = largest variant + tag; *niche optimization* lets `Option<&T>`, `Option<Box<T>>` and `Option<NonZeroU32>` be the same size as the inner type.",
                "`#[non_exhaustive]` forces downstream `match` to include `_`.")),
        Card("Pattern syntax",
             TABLE([
                 ["Literal", "`42`  `'x'`  `\"s\"`  `true`"],
                 ["Range", "`1..=5`  `'a'..='z'`  `..=0`  `10..`"],
                 ["Binding", "`x`  `mut x`  `ref x`  `ref mut x`"],
                 ["Binding with test", "`n @ 1..=9`  `whole @ Some(_)`"],
                 ["Wildcard / rest", "`_`  `..`"],
                 ["Tuple", "`(a, _, c)`  `(first, ..)`"],
                 ["Struct", "`Point { x, y: 0, .. }`"],
                 ["Tuple struct / variant", "`Some(v)`  `Shape::Rect(w, h)`"],
                 ["Reference", "`&x`  `&mut x`  `&(a, b)`"],
                 ["Slice", "`[]`  `[x]`  `[first, .., last]`  `[head, tail @ ..]`"],
                 ["Or", "`Ok(n) | Err(n)`  `'a' | 'e' | 'i'`"],
                 ["Guard", "`Some(x) if x > 0 =>`"],
                 ["`if let` guard {1.95}", "`Some(s) if let Ok(n) = s.parse::<i32>() =>`"],
                 ["Path / const", "`None`  `MAX`  `Self::ZERO`"],
             ], header=["Kind", "Example"], widths=[.34, .66]),
             P("**Default binding modes** (\"match ergonomics\"): matching a `&Option<T>` against `Some(x)` binds `x: &T` automatically.", size=.9)),
        Card("match rules",
             UL("Arms are tried top to bottom; `match` must be **exhaustive**. The compiler reports missing cases.",
                "**Irrefutable** patterns (always match) appear in `let`, function parameters and `for`. **Refutable** patterns need `match`, `if let`, `while let` or `let … else`.",
                "Every arm must have the same type, or diverge (`!`).",
                "Guards and `if let` guards do not count toward exhaustiveness.",
                "`matches!(v, pat)` turns a pattern test into a `bool`; `assert_matches!` {1.96} asserts it.")),
        Card("Traits",
             CODE("""
                pub trait Shape {
                    const SIDES: u32;                       // associated const
                    type Unit;                              // associated type
                    fn area(&self) -> f64;                  // required
                    fn name(&self) -> String { "shape".into() }   // provided (default)
                }
                pub trait Solid: Shape + Clone {            // supertraits
                    fn volume(&self) -> f64;
                }
                impl Shape for Circle {
                    const SIDES: u32 = 0;
                    type Unit = f64;
                    fn area(&self) -> f64 { 3.14 * self.r * self.r }
                }
                """),
             UL("A trait's methods are usable only when the trait is in scope (`use path::Trait;`).",
                "Implement your own traits for any type, and any trait for your own types."),
             ),
        Card("Generics",
             CODE("""
                fn max<T: PartialOrd>(a: T, b: T) -> T { if a > b { a } else { b } }
                fn show<T>(x: T) -> String where T: Display + Clone { x.to_string() }
                struct Pair<T, U = T> { a: T, b: U }        // default type param
                impl<T: Display> Pair<T> { fn print(&self) { … } }
                impl Pair<f64> { fn sum(&self) -> f64 { self.a + self.b } } // specific impl
                struct Buf<const N: usize> { data: [u8; N] } // const generics
                fn first<T, const N: usize>(a: [T; N]) -> Option<T> { a.into_iter().next() }
                let b = Buf::<16> { data: [0; 16] };
                """),
             UL("Generics are **monomorphized**: one copy of machine code per concrete type. This makes them fast but can increase binary size.",
                "Bounds go inline (`T: Trait`) or in a `where` clause (needed for complex bounds).",
                "Const generic parameters can be integers, `bool` or `char`.")),
        Card("impl Trait",
             CODE("""
                fn total(xs: impl IntoIterator<Item = u32>) -> u32 { xs.into_iter().sum() }
                fn evens() -> impl Iterator<Item = u32> { (0..).step_by(2) }
                fn adder(n: i32) -> impl Fn(i32) -> i32 { move |x| x + n }
                fn view<'a>(v: &'a [u8]) -> impl Iterator<Item = &'a u8> + use<'a> { v.iter() }
                trait Repo { fn ids(&self) -> impl Iterator<Item = u64>; }  // RPITIT (1.75)
                """),
             UL("**Argument position**: anonymous generic parameter (the caller picks the type).",
                "**Return position**: one concrete hidden type (the callee picks). Cannot return two different types; use `Box<dyn Trait>` or an enum.",
                "`use<…>` lists exactly which generics the hidden type may capture (1.82).")),
        Card("Trait objects & dynamic dispatch", vtable,
             CODE("""
                let shapes: Vec<Box<dyn Shape>> = vec![Box::new(c), Box::new(r)];
                let total: f64 = shapes.iter().map(|s| s.area()).sum();
                fn draw(s: &dyn Shape) { … }
                let sup: &dyn Shape = solid_ref;     // trait upcasting (1.86)
                """),
             H("dyn compatibility (\"object safety\")"),
             UL("No generic methods (unless `where Self: Sized`)",
                "No `Self` by value in arguments or returns (unless `where Self: Sized`)",
                "No associated consts and no static functions without a receiver",
                "Supertraits must also be dyn-compatible; `Sized` cannot be a supertrait"),
             P("Default trait-object lifetimes: `Box<dyn Trait>` means `Box<dyn Trait + 'static>`; `&'a dyn Trait` means `&'a (dyn Trait + 'a)`.", size=.85)),
        Card("Static vs dynamic dispatch",
             TABLE([["Mechanism", "`T: Trait`, `impl Trait`", "`dyn Trait`"],
                    ["Resolution", "compile time (monomorphized)", "runtime vtable lookup"],
                    ["Inlining", "yes", "rarely"],
                    ["Code size", "one copy per type", "one copy"],
                    ["Heterogeneous collections", "no", "yes: `Vec<Box<dyn T>>`"],
                    ["Pointer size", "thin", "fat (data + vtable)"]],
                   header=["", "Static", "Dynamic"], widths=[.34, .36, .30])),
        Card("Coherence & the orphan rule",
             UL("You may `impl Trait for Type` only if the trait **or** the type is local to your crate (with some generic subtleties).",
                "This guarantees there is at most one impl per (trait, type) pair across all crates.",
                "**Newtype pattern:** wrap a foreign type, `struct Wrapper(Vec<String>);`, to implement a foreign trait on it.",
                "**Blanket impls:** `impl<T: Display> ToString for T`. Writing your own blanket impl can conflict with downstream impls, so it is a breaking change to add one later.")),
        Card("Derivable traits",
             TABLE([
                 ["`Debug`", "`{:?}` formatting"],
                 ["`Clone`, `Copy`", "duplication"],
                 ["`PartialEq`, `Eq`", "`==`; `Eq` asserts reflexivity (not for floats)"],
                 ["`PartialOrd`, `Ord`", "`<` etc.; lexicographic by field/variant order"],
                 ["`Hash`", "use as `HashMap` key (must agree with `Eq`)"],
                 ["`Default`", "`T::default()`; enums mark one variant `#[default]`"],
             ], header=["Derive", "Gives you"], widths=[.36, .64]),
             P("Other derives (`Serialize`, `Error`…) come from procedural-macro crates (sheet 13).", size=.85)),
        Card("Associated types vs generic params",
             CODE("""
                trait Iterator { type Item; fn next(&mut self) -> Option<Self::Item>; }
                trait From<T> { fn from(value: T) -> Self; }
                // one Item per iterator type; many From<T> impls per type
                fn sum_all<I>(it: I) -> i64 where I: Iterator<Item = i64> { it.sum() }
                trait Lending { type Item<'a> where Self: 'a;   // GAT (1.65)
                                fn next(&mut self) -> Option<Self::Item<'_>>; }
                """),
             P("Use an associated type when a type implements the trait only once; use a generic parameter when multiple impls make sense.", size=.9)),
        Card("Fully qualified syntax",
             CODE("""
                trait Pilot { fn fly(&self); }  trait Wizard { fn fly(&self); }
                Pilot::fly(&person);
                <Person as Wizard>::fly(&person);
                <Vec<u8> as Default>::default();
                <T as Iterator>::Item
                """),
             P("Needed when names collide or when calling associated functions without a receiver.", size=.9)),
        Card("Closure traits", fn_traits,
             P("Every closure implements the most permissive set its body allows. Accept `impl FnOnce` when you call once, `FnMut` for repeated mutation, `Fn` for shared and concurrent use. Plain `fn` items and fn pointers implement all three. Async variants: `AsyncFn`, `AsyncFnMut`, `AsyncFnOnce` (1.85).", size=.9)),
        Card("Type layout & repr",
             KV([("#[repr(Rust)]", "default: field order unspecified, may be reordered"),
                 ("#[repr(C)]", "C-compatible field order and padding (FFI)"),
                 ("#[repr(transparent)]", "same layout as the single non-ZST field"),
                 ("#[repr(u8)] etc.", "explicit enum discriminant type"),
                 ("#[repr(packed)]", "no padding (references to fields are unaligned: careful)"),
                 ("#[repr(align(64))]", "minimum alignment, e.g. to avoid false sharing")], tw=.42),
             P("`size_of::<T>()`, `align_of::<T>()` and `offset_of!(T, field)` (1.77) inspect layout at compile time.", size=.9)),
        Card("Marker traits & Sized",
             KV([("Sized", "size known at compile time; implicit bound on all generics"),
                 ("?Sized", "opt out: `fn f<T: ?Sized>(x: &T)` accepts `str`, `[T]`, `dyn Trait`"),
                 ("Copy", "bitwise-copyable"),
                 ("Send / Sync", "thread safety (sheet 3)"),
                 ("Unpin", "safe to move after being pinned (most types)"),
                 ("PhantomData<T>", "zero-sized marker: claim ownership of or variance over `T`")], tw=.34)),
        Card("Unions",
             CODE("""
                #[repr(C)]
                union IntOrFloat { i: u32, f: f32 }
                let u = IntOrFloat { f: 1.0 };
                let bits = unsafe { u.i };       // reading a field is unsafe
                """),
             P("Fields must be `Copy` or wrapped in `ManuallyDrop`. Mainly for FFI; prefer enums.", size=.9)),
    ])
