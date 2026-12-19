from .common import *

mem = DIAGRAM(
    430,
    nodes={
        "sp": dict(x=.02, y=.13, w=.14, h=.15, style="dark", label="ptr", mono=True),
        "sl": dict(x=.16, y=.13, w=.14, h=.15, style="tint", label="len 5", mono=True),
        "sc": dict(x=.30, y=.13, w=.14, h=.15, style="tint", label="cap 8", mono=True),
        "heap": dict(x=.62, y=.40, w=.36, h=.15, style="code", label="h e l l o · · ·", mono=True),
        "r": dict(x=.02, y=.50, w=.16, h=.15, style="dark", label="ptr", mono=True),
        "tp": dict(x=.02, y=.83, w=.14, h=.15, style="dark", label="ptr", mono=True),
        "tl": dict(x=.16, y=.83, w=.14, h=.15, style="tint", label="len 3", mono=True),
    },
    edges=[("sp", "heap", "owns", {"start": (.78, 1), "end": (0, .5)}),
           ("r", "sp", "borrows", {"start": (.25, 0), "end": (.286, 1), "side": 0}),
           ("tp", "heap", "points into", {"start": (.5, 0)})],
    labels=[(.02, .09, "let s = String::from(\"hello\");  // 24 bytes on the stack", {"font": "mono", "color": "#231f1c"}),
            (.62, .36, "heap (freed when s drops)", {}),
            (.20, .595, "let r = &s;  // &String, 8 bytes", {"font": "mono", "color": "#231f1c"}),
            (.32, .925, "let t: &str = &s[1..4];  // ptr + len, 16 bytes", {"font": "mono", "color": "#231f1c"})],
)

POSTER = Poster(
    3, "Language II: Ownership, Borrowing & Lifetimes",
    "The rules that give Rust memory safety without a garbage collector: moves, copies, references, lifetimes, drop and interior mutability",
    "lang", short="Ownership", slug="ownership", crates="the core language",
    cards=[
        Card("The three ownership rules",
             UL("Every value has exactly **one owner** (a variable, field, or container slot).",
                "Ownership can be **moved**. After a move the old binding can no longer be used.",
                "When the owner goes out of scope the value is **dropped** (destructor runs, memory freed)."),
             NOTE("These rules are checked entirely at compile time. There is no runtime cost and no GC.", label="Key idea")),
        Card("Moves", CODE("""
                let s1 = String::from("hi");
                let s2 = s1;              // move: s1 is now invalid
                // println!("{s1}");      // error[E0382]: borrow of moved value
                takes(s2);                // moved into the function
                let s3 = gives();         // moved out of the function
                let v = vec![s3];         // moved into the vector
                let s4 = v.into_iter().next().unwrap();  // moved back out
                """),
             UL("A move is a shallow, bitwise copy plus static invalidation of the source; the heap data never moves.",
                "Partial moves: moving one field out of a struct makes only that field unusable.",
                "You cannot move out of a borrowed reference: use `clone()`, `mem::take`, `mem::replace` or `Option::take`.")),
        Card("Copy vs Clone",
             TABLE([["`Copy`", "Implicit bitwise duplicate on assignment or pass-by-value. Source stays valid.", "Integers, floats, `bool`, `char`, `&T`, raw pointers, fn pointers, tuples and arrays of `Copy`"],
                    ["`Clone`", "Explicit `.clone()`; may allocate (deep copy).", "`String`, `Vec<T>`, `Box<T>`, `Rc<T>` (bumps a count)"]],
                   header=["Trait", "Semantics", "Typical types"], widths=[.16, .42, .42]),
             UL("`Copy` requires `Clone` and is incompatible with `Drop`.",
                "`&mut T` is never `Copy` (exclusive access); `&T` always is.",
                "`#[derive(Clone, Copy)]` on small plain-data structs.")),
        Card("Borrowing rules",
             P("At any point in time, a value may have **either**"),
             UL("any number of shared references `&T` (read-only), **or**",
                "exactly one exclusive reference `&mut T` (read-write)."),
             P("and every reference must be valid (non-dangling) for as long as it is used. *Aliasing XOR mutability.*"),
             CODE("""
                let mut v = vec![1, 2, 3];
                let first = &v[0];        // shared borrow starts
                // v.push(4);             // E0502: v is mutably borrowed while `first` lives
                println!("{first}");      // last use: borrow ends here (NLL)
                v.push(4);                // fine now
                """),
             P("Non-lexical lifetimes (NLL): a borrow lasts until its *last use*, not until the end of the scope.", size=.9)),
        Card("What a String and its borrows look like in memory", mem,
             P("`String`, `Vec<T>` and `Box<T>` own heap data; references are pointers checked by the compiler. Slices and trait objects are *fat pointers* that carry a length or a vtable.", size=.9),
             span=2),
        Card("Slices",
             CODE("""
                let a = [1, 2, 3, 4, 5];
                let mid: &[i32] = &a[1..4];     // [2, 3, 4]
                fn sum(xs: &[i32]) -> i32 { xs.iter().sum() }
                sum(&a); sum(&vec); sum(mid);   // arrays and Vecs coerce
                let w: &str = &string[..5];
                fn first_word(s: &str) -> &str { s.split(' ').next().unwrap_or("") }
                """),
             P("Accept `&[T]` and `&str` in APIs: callers can pass arrays, `Vec`, `String` and slices of them through *deref coercion*.", size=.9)),
        Card("Lifetimes",
             CODE("""
                fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
                    if x.len() > y.len() { x } else { y }
                }
                struct Parser<'src> { input: &'src str, pos: usize }
                impl<'src> Parser<'src> {
                    fn rest(&self) -> &'src str { &self.input[self.pos..] }
                }
                fn pick<'a, 'b: 'a>(x: &'a u8, y: &'b u8) -> &'a u8 { y } // 'b outlives 'a
                fn apply<F>(f: F) where F: for<'x> Fn(&'x str) -> &'x str {}  // HRTB
                """),
             UL("Lifetimes are *names for regions of code* where a reference must stay valid. They never change runtime behaviour.",
                "`'a` on input and output says the result borrows from those inputs.",
                "`'static`: valid for the whole program (string literals, leaked boxes, owned data with no borrows).",
                "`T: 'a` means all references inside `T` outlive `'a`; `T: 'static` means `T` holds no non-static borrows.",
                "`'_` is the anonymous lifetime: `impl Iterator<Item = &'_ str>`, `Parser<'_>`.")),
        Card("Lifetime elision rules",
             P("In function signatures you can usually omit lifetimes:"),
             UL("**1.** Each elided input reference gets its own lifetime parameter.",
                "**2.** If there is exactly one input lifetime, it is assigned to all elided output lifetimes.",
                "**3.** If one input is `&self` or `&mut self`, its lifetime is assigned to all elided outputs."),
             CODE("""
                fn first(s: &str) -> &str                // rule 2
                fn get(&self, k: &str) -> &V             // rule 3: tied to self
                fn both(a: &str, b: &str) -> &str        // error: ambiguous, annotate
                """),
             P("Edition 2024: `impl Trait` in return position captures **all** in-scope generic and lifetime parameters. Narrow it with `use<'a, T>` (precise capturing, 1.82).", size=.9)),
        Card("Drop, RAII and scope",
             CODE("""
                struct Guard(&'static str);
                impl Drop for Guard {
                    fn drop(&mut self) { println!("drop {}", self.0); }
                }
                {
                    let _a = Guard("a");
                    let _b = Guard("b");
                }               // prints "drop b" then "drop a"
                drop(x);        // std::mem::drop: drop early
                """),
             UL("Locals drop in **reverse** declaration order; struct fields and elements in **declaration** order.",
                "Temporaries drop at the end of the enclosing statement (Edition 2024 shortens the tail-expression and `if let` scrutinee scopes).",
                "RAII: files, locks (`MutexGuard`) and sockets release resources in `Drop`.",
                "You cannot call `x.drop()` directly; use `drop(x)`.",
                "`mem::forget(x)` and `ManuallyDrop<T>` skip the destructor. This is safe, but it leaks.",
                "`mem::DropGuard::new(value, |v| cleanup(v))` {1.100} runs a closure on drop; `DropGuard::dismiss` disarms it.")),
        Card("Common borrow-checker errors",
             TABLE([
                 ["E0382", "use of moved value", "borrow (`&x`) instead, `clone()`, or restructure"],
                 ["E0499", "two `&mut` borrows at once", "shorten scopes; `split_at_mut`, `get_disjoint_mut`, `iter_mut`"],
                 ["E0502", "`&mut` while `&` is alive", "finish reading first; copy the value out; index after the mutation"],
                 ["E0505", "move out while borrowed", "end the borrow before moving"],
                 ["E0507", "move out of a borrow", "`clone()`, `mem::take`, `Option::take`, `as_ref()`"],
                 ["E0597", "value does not live long enough", "keep the owner alive longer; return owned data"],
                 ["E0716", "temporary dropped while borrowed", "bind the temporary to a `let` first"],
                 ["E0106", "missing lifetime specifier", "add `<'a>` or return an owned type"],
                 ["E0373", "closure may outlive borrowed value", "`move` closure; scoped threads"],
                 ["E0596", "borrow as mutable of immutable", "declare `let mut`; take `&mut self`"],
             ], header=["Code", "Problem", "Typical fix"], widths=[.14, .38, .48])),
        Card("Working with the borrow checker",
             CODE("""
                let (left, right) = v.split_at_mut(mid);   // two disjoint &mut
                let [a, b] = v.get_disjoint_mut([0, 3]).unwrap(); // (1.86)
                let p = &mut point; let (x, y) = (&mut p.x, &mut p.y); // fields are disjoint
                let old = std::mem::replace(&mut self.buf, Vec::new());
                let taken = std::mem::take(&mut self.name);   // leaves Default
                std::mem::swap(&mut a, &mut b);
                if let Some(n) = self.next.take() { … }        // Option::take
                """),
             UL("Borrow struct fields separately instead of calling `&mut self` methods twice.",
                "Use indices or keys (arena pattern) instead of long-lived references in graphs.",
                "Two-phase borrows make `v.push(v.len())` legal.")),
        Card("Interior mutability",
             P("Mutation through a shared `&T`, with the aliasing rules enforced in a different way:"),
             TABLE([
                 ["`Cell<T>`", "copy or swap values in and out (`get`, `set`, `replace`, `take`)", "no", "zero cost"],
                 ["`RefCell<T>`", "`borrow()` / `borrow_mut()` checked at runtime", "no", "panics on conflict"],
                 ["`OnceCell<T>`", "write once, then read", "no", "init check"],
                 ["`LazyCell<T, F>`", "initialized on first deref", "no", "init check"],
                 ["`Mutex<T>` / `RwLock<T>`", "lock to obtain a guard", "yes", "blocking"],
                 ["`OnceLock<T>` / `LazyLock<T>`", "thread-safe once and lazy", "yes", "atomic check"],
                 ["`Atomic*`", "lock-free integer, bool and pointer ops", "yes", "CPU atomics"],
                 ["`UnsafeCell<T>`", "the primitive all of the above build on", "—", "unsafe"],
             ], header=["Type", "Access model", "Sync?", "Cost"], widths=[.3, .44, .1, .16])),
        Card("Ownership in API design",
             TABLE([
                 ["Read it", "`&T`, `&str`, `&[T]`, `impl AsRef<Path>`"],
                 ["Modify it", "`&mut T`"],
                 ["Keep or consume it", "`T`, `String`, `Vec<T>`, `impl Into<String>`"],
                 ["Maybe clone", "`Cow<'a, str>`"],
                 ["Share it", "`Rc<T>` (one thread), `Arc<T>` (many threads)"],
                 ["Builder chaining", "`fn name(mut self, n: …) -> Self`"],
             ], header=["Caller wants to…", "Parameter type"], widths=[.34, .66]),
             P("Return owned values from constructors and fallible operations. Borrow from `self` only when the result is a view into `self`.", size=.9)),
        Card("Variance (subtyping of lifetimes)",
             P("`'long` is a subtype of `'short`. Variance says whether a type constructor preserves that:", size=.95),
             TABLE([
                 ["`&'a T`", "covariant", "covariant"],
                 ["`&'a mut T`", "covariant", "**invariant**"],
                 ["`Box<T>`, `Vec<T>`, `Option<T>`", "—", "covariant"],
                 ["`Cell<T>`, `RefCell<T>`, `UnsafeCell<T>`", "—", "**invariant**"],
                 ["`fn(T) -> U`", "—", "**contra**variant in T, covariant in U"],
                 ["`*const T` / `*mut T`", "—", "covariant / invariant"],
                 ["`PhantomData<T>`", "—", "covariant (acts as if it owns T)"],
             ], header=["Type", "in 'a", "in T"], widths=[.44, .2, .36]),
             P("Invariance of `&mut T` prevents writing a short-lived reference into a long-lived slot.", size=.85)),
        Card("Send & Sync",
             KV([("Send", "Safe to **move** to another thread (ownership transfer)."),
                 ("Sync", "Safe to **share** `&T` between threads (`T: Sync` ⇔ `&T: Send`)."),
                 ], tw=.2),
             TABLE([
                 ["Most types, `Arc<T>`, `Mutex<T>`", "✓", "✓"],
                 ["`Rc<T>`, raw pointers", "✗", "✗"],
                 ["`Cell<T>`, `RefCell<T>`", "✓", "✗"],
                 ["`MutexGuard<T>`", "✗", "✓"],
             ], header=["Type", "Send", "Sync"], widths=[.6, .2, .2]),
             P("Auto traits: implemented automatically when all fields are. Opt out with a `PhantomData<*const ()>` field. Implementing them manually needs `unsafe impl`.", size=.85)),
        Card("Where values live",
             UL("**Stack:** locals and function arguments of known size. Moving a value copies its bytes.",
                "**Heap:** `Box`, `Vec`, `String`, `Rc`/`Arc`. The allocation is freed when its owner drops.",
                "**Static memory:** `static` items and string literals (`'static`).",
                "**Sized vs DST:** `[T]`, `str` and `dyn Trait` have no compile-time size; they always sit behind a pointer. Generic parameters are implicitly `T: Sized`; write `T: ?Sized` to accept DSTs.")),
        Card("Smart pointers at a glance",
             KV([("Box<T>", "single owner, heap; recursive types, trait objects, large values"),
                 ("Rc<T> / Weak<T>", "shared ownership, single thread; `Weak` breaks cycles"),
                 ("Arc<T> / Weak<T>", "atomic reference count, thread-safe"),
                 ("Cow<'a, B>", "borrowed until a mutation forces an owned copy"),
                 ("Pin<P>", "pointee will not move (self-referential futures)")], tw=.32),
             P("Details and memory layouts on sheet 8.", size=.85)),
    ])
