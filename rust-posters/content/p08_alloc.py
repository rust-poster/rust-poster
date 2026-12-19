from .common import *

layouts = DIAGRAM(
    560,
    nodes={
        "b": dict(x=.01, y=.08, w=.12, h=.11, style="dark", label="ptr", mono=True),
        "bh": dict(x=.30, y=.08, w=.22, h=.11, style="code", label="T", mono=True),
        "vp": dict(x=.01, y=.31, w=.12, h=.11, style="dark", label="ptr", mono=True),
        "vc": dict(x=.13, y=.31, w=.12, h=.11, style="tint", label="cap 4", mono=True),
        "vl": dict(x=.25, y=.31, w=.12, h=.11, style="tint", label="len 3", mono=True),
        "vh": dict(x=.50, y=.31, w=.48, h=.11, style="code", label="[ a | b | c | · ]", mono=True),
        "rp": dict(x=.01, y=.56, w=.12, h=.11, style="dark", label="ptr", mono=True),
        "rh": dict(x=.30, y=.56, w=.68, h=.11, style="code", label="strong 2 | weak 1 | T", mono=True),
        "rp2": dict(x=.01, y=.76, w=.12, h=.11, style="dark", label="ptr", mono=True),
        "dp": dict(x=.60, y=.83, w=.12, h=.11, style="dark", label="data", mono=True),
        "dv": dict(x=.72, y=.83, w=.12, h=.11, style="dark", label="vtable", mono=True),
    },
    edges=[("b", "bh"), ("vp", "vh", None, {"start": (.5, 1), "end": (.5, 1), "via": [(.07, .47), (.74, .47)]}), ("rp", "rh"), ("rp2", "rh")],
    labels=[(.01, .055, "Box<T>: 8 bytes → one heap value", {"font": "mono-b", "color": "#231f1c"}),
            (.01, .285, "Vec<T> / String: 24 bytes (ptr, capacity, length)", {"font": "mono-b", "color": "#231f1c"}),
            (.01, .535, "Rc<T> / Arc<T>: 8 bytes each; counts live with the value", {"font": "mono-b", "color": "#231f1c"}),
            (.15, .83, "a second clone", {}),
            (.60, .80, "Box<dyn Trait>: 16 bytes", {"font": "mono-b", "color": "#231f1c"})],
)

choose_ptr = DIAGRAM(
    380,
    nodes={
        "q1": dict(x=.30, y=.01, w=.40, h=.14, style="dark", label="More than one owner?"),
        "box": dict(x=.01, y=.30, w=.25, h=.16, style="accent", label="Box<T>\n(or plain value)"),
        "q2": dict(x=.37, y=.30, w=.26, h=.16, style="dark", label="Across threads?"),
        "rc": dict(x=.12, y=.62, w=.30, h=.16, style="tint", label="Rc<T>\n+ RefCell<T> to mutate"),
        "arc": dict(x=.58, y=.62, w=.40, h=.16, style="tint", label="Arc<T>\n+ Mutex / RwLock / atomics"),
        "weak": dict(x=.20, y=.86, w=.60, h=.13, style="outline", label="Cycles or back-pointers? → Weak<T>"),
    },
    edges=[("q1", "box", "no"), ("q1", "q2", "yes"), ("q2", "rc", "no", {"at": (.335, .53)}), ("q2", "arc", "yes", {"at": (.685, .53)})],
)

POSTER = Poster(
    8, "alloc: Heap, Smart Pointers & Collections",
    "Everything that needs a heap but not an operating system: Box, Rc, Arc, Vec, String, collections, Cow, the allocator API",
    "alloc", short="alloc", slug="alloc", crates="alloc::*  (also std::*)",
    cards=[
        Card("About the alloc crate",
             P("`alloc` adds heap-allocated types on top of `core`. It needs a **global allocator** but no OS, so it works in kernels, embedded targets with a heap, and wasm. `std` re-exports all of it."),
             CODE("""
                #![no_std]
                extern crate alloc;
                use alloc::{boxed::Box, vec::Vec, string::String, format};

                #[global_allocator]
                static HEAP: MyAllocator = MyAllocator::new();   // e.g. linked_list_allocator
                """),
             P("Modules: `alloc` `borrow` `boxed` `collections` `ffi` `fmt` `rc` `slice` `str` `string` `sync` `task` `vec`. Macros: `vec!` `format!`.", size=.9)),
        Card("Memory layouts", layouts,
             P("Moving any of these copies only the stack part; the heap block stays put. `Vec<T>` with `cap == 0` (or zero-sized `T`) never allocates.", size=.9),
             span=2),
        Card("Box<T>", Tag("boxed"),
             CODE("""
                let b = Box::new(5);
                enum List { Cons(i32, Box<List>), Nil }    // recursive type
                let s: Box<dyn Error + Send + Sync> = "oops".into();
                let big: Box<[u8]> = vec![0; 1 << 20].into_boxed_slice();
                let n = *b;                                // move out by deref
                """),
             KV([("new · pin · new_uninit", "construct (`new_uninit` 1.82)"),
                 ("leak", "`&'static mut T` (never freed)"),
                 ("into_raw · from_raw", "raw pointer round trip"),
                 ("into_non_null · from_non_null", "`NonNull` round trip {1.99}"),
                 ("take · map", "`Box::take(b)` / `Box::map(b, f)` {1.100}"),
                 ("new_in · allocator", "custom allocator {1.100}"),
                 ("downcast::<T>()", "on `Box<dyn Any>`")], tw=.44)),
        Card("Rc<T> and Arc<T>", Tag("rc · sync"),
             CODE("""
                use std::rc::{Rc, Weak};
                let a = Rc::new(String::from("shared"));
                let b = Rc::clone(&a);          // count +1, no deep copy
                assert_eq!(Rc::strong_count(&a), 2);
                let w: Weak<String> = Rc::downgrade(&a);
                if let Some(s) = w.upgrade() { println!("{s}"); }
                let mut c = Rc::new(vec![1]);
                Rc::make_mut(&mut c).push(2);   // clone-on-write if shared
                """),
             KV([("clone · strong_count · weak_count", "reference counting"),
                 ("downgrade · Weak::upgrade", "non-owning handles"),
                 ("get_mut · make_mut", "unique access / clone-on-write"),
                 ("try_unwrap · into_inner · unwrap_or_clone", "get `T` back out"),
                 ("ptr_eq", "same allocation?"),
                 ("new_cyclic", "build self-referential structures"),
                 ("map", "`Rc::map(rc, f)` {1.100}")], tw=.48),
             P("`Arc` has the same API with atomic counts (`Send + Sync` when `T: Send + Sync`). `Rc<str>`, `Arc<[T]>` and `From<Vec<T>>` give cheap shared immutable data.", size=.9)),
        Card("Choosing a smart pointer", choose_ptr),
        Card("Vec<T>", Tag("vec"),
             TABLE([
                 ["Create", "`Vec::new()` `with_capacity(n)` `vec![a, b]` `vec![0; n]` `Vec::from_fn` {1.100} `collect()`"],
                 ["Add", "`push` `push_mut` {1.95} `insert(i, v)` `extend` `extend_from_slice` `append(&mut other)`"],
                 ["Remove", "`pop` `pop_if(p)` (1.86) `remove(i)` `swap_remove(i)` `truncate` `clear` `drain(range)` `retain(p)` `retain_mut` `dedup` `dedup_by_key` `extract_if(range, p)` (1.87)"],
                 ["Capacity", "`len` `capacity` `reserve` `reserve_exact` `try_reserve` `shrink_to_fit` `shrink_to` `spare_capacity_mut`"],
                 ["Reshape", "`split_off(i)` `splice(range, iter)` `resize(n, v)` `resize_with` `into_boxed_slice` `leak`"],
                 ["Raw", "`as_ptr` `as_mut_ptr` `set_len` (unsafe) `into_raw_parts` {1.93} `into_parts`/`from_parts` {1.99}"],
                 ["Allocator", "`new_in` `with_capacity_in` `allocator()` {1.100}"],
             ], header=["Group", "Methods (plus all slice methods via Deref)"], widths=[.17, .83]),
             UL("Amortized O(1) `push`; growth roughly doubles capacity.",
                "Indexing out of bounds panics; use `get(i)` for an `Option`.",
                "`swap_remove` is O(1) but changes order; `remove` is O(n).")),
        Card("String", Tag("string"),
             TABLE([
                 ["Create", "`String::new()` `with_capacity` `from(\"…\")` `\"…\".to_string()` `format!(…)` `from_utf8(vec)?` `from_utf8_lossy(&b)` `from_utf16(&w)?`"],
                 ["Add", "`push(char)` `push_str(&str)` `insert(i, c)` `insert_str` `+ &str` `+=` `write!(s, …)` `extend(chars)`"],
                 ["Remove", "`pop` `remove(i)` `truncate(n)` `clear` `drain(range)` `retain(p)` `replace_range(r, s)` `split_off(i)`"],
                 ["View", "`as_str` `as_bytes` `len` `capacity` `chars` (+ all `str` methods via Deref)"],
                 ["Convert", "`into_bytes` `into_boxed_str` `leak` `into_raw_parts` {1.93} `from_utf8_lossy_owned` {1.99} `from_utf16le` {1.98}"],
                 ["Transform (on str)", "`to_uppercase` `to_lowercase` `replace(a, b)` `replacen` `repeat(n)` `to_ascii_lowercase`"],
             ], header=["Group", "Methods"], widths=[.2, .8]),
             P("`ToString` is implemented for every `T: Display`. `String + &str` consumes the left side; `format!` never does.", size=.9)),
        Card("Collections in alloc", Tag("collections"),
             TABLE([
                 ["`Vec<T>`", "growable array", "default choice"],
                 ["`VecDeque<T>`", "ring buffer", "queue / deque: O(1) both ends"],
                 ["`LinkedList<T>`", "doubly linked", "O(1) splice; rarely the right choice"],
                 ["`BTreeMap<K, V>`", "B-tree", "sorted map, range queries"],
                 ["`BTreeSet<T>`", "B-tree", "sorted set"],
                 ["`BinaryHeap<T>`", "binary max-heap", "priority queue"],
             ], header=["Type", "Structure", "Use for"], widths=[.3, .28, .42]),
             P("`HashMap` and `HashSet` need OS randomness for their default hasher, so they live in `std` (sheet 9).", size=.9)),
        Card("BTreeMap & BTreeSet", Tag("collections::btree_map"),
             CODE("""
                let mut m = BTreeMap::new();
                m.insert(3, "c"); m.insert(1, "a"); m.insert(2, "b");
                for (k, v) in &m { }                      // sorted: 1, 2, 3
                for (k, v) in m.range(2..) { }            // 2, 3
                *m.entry(4).or_insert("d") = "D";
                let (lo, _) = m.first_key_value().unwrap();
                m.pop_last();
                """),
             KV([("insert get get_mut remove contains_key", "O(log n)"),
                 ("entry(k)", "`or_insert` `or_insert_with` `or_default` `and_modify`"),
                 ("range(r) range_mut(r)", "ordered sub-range iteration"),
                 ("first_key_value last_key_value pop_first pop_last", "extremes"),
                 ("split_off(&k) append(&mut o) retain(p) extract_if", "bulk operations"),
                 ("BTreeSet", "`union` `intersection` `difference` `is_subset` `range`")], tw=.55)),
        Card("VecDeque & BinaryHeap", Tag("collections"),
             CODE("""
                let mut q = VecDeque::from([2, 3]);
                q.push_front(1); q.push_back(4);          // [1, 2, 3, 4]
                q.pop_front(); q.rotate_left(1);
                let (a, b) = q.as_slices(); q.make_contiguous();

                let mut h = BinaryHeap::new();             // max-heap
                h.push(5); h.push(9); h.push(1);
                assert_eq!(h.pop(), Some(9));
                let mut mn = BinaryHeap::new();            // min-heap
                mn.push(Reverse(5));
                """),
             P("VecDeque also has `front` `back` `range` `truncate` `pop_front_if` {1.93} `push_back_mut` {1.95}. BinaryHeap: `peek` `peek_mut` `into_sorted_vec` `into_vec` `drain`; `BinaryHeap::from(vec)` is O(n).", size=.9)),
        Card("Cow & ToOwned", Tag("borrow"),
             CODE("""
                use std::borrow::Cow;
                fn normalize(s: &str) -> Cow<'_, str> {
                    if s.contains('\\t') { Cow::Owned(s.replace('\\t', "    ")) }
                    else { Cow::Borrowed(s) }                 // no allocation
                }
                let mut c = normalize(input);
                c.to_mut().push('!');                         // clones only if borrowed
                let owned: String = c.into_owned();
                """),
             KV([("ToOwned", "generalized `Clone` for borrowed data: `str` → `String`, `[T]` → `Vec<T>`, `Path` → `PathBuf`"),
                 ("Cow<'a, B>", "`Borrowed(&'a B)` or `Owned(B::Owned)`; derefs to `&B`")], tw=.25)),
        Card("Allocation APIs", Tag("alloc::alloc"),
             KV([("Layout", "size + alignment: `Layout::new::<T>()`, `array::<T>(n)`, `from_size_align`, `extend`, `pad_to_align`, `repeat` {1.95}"),
                 ("GlobalAlloc", "`unsafe trait`: `alloc` `dealloc` `realloc` `alloc_zeroed`; implement for `#[global_allocator]`"),
                 ("alloc / dealloc / realloc", "free functions calling the global allocator (unsafe)"),
                 ("handle_alloc_error(layout)", "abort on out-of-memory"),
                 ("Allocator {1.100}", "per-collection allocators: `allocate`, `deallocate`, `grow`, `shrink`"),
                 ("Global {1.100}", "the `Allocator` handle for the global allocator; default `A` parameter"),
                 ("System", "the OS allocator (in `std::alloc`)")], tw=.3),
             CODE("""
                let arena = MyBump::new();
                let mut v: Vec<u32, &MyBump> = Vec::new_in(&arena);
                let b = Box::new_in(42, &arena);
                """)),
        Card("Slices & str methods that allocate", Tag("slice · str"),
             KV([("to_vec() into_vec()", "copy a slice / convert `Box<[T]>`"),
                 ("sort() sort_by(cmp) sort_by_key(f)", "stable sort (driftsort)"),
                 ("sort_by_cached_key(f)", "computes each key once"),
                 ("concat() join(sep)", "`[\"a\", \"b\"].join(\"-\")`"),
                 ("repeat(n)", "`\"ab\".repeat(3)`, `[0].repeat(4)`"),
                 ("to_lowercase() to_uppercase()", "Unicode-aware, new String"),
                 ("replace() replacen()", "new String"),
                 ("into_string() into_boxed_bytes()", "`Box<str>` conversions")], tw=.46)),
        Card("ffi · task · fmt", Tag("misc"),
             KV([("ffi::CString", "owned NUL-terminated string: `CString::new(\"x\")?`, `as_ptr`, `into_raw`/`from_raw`"),
                 ("NulError / IntoStringError", "construction and conversion errors"),
                 ("task::Wake", "implement `fn wake(self: Arc<Self>)`, then `Waker::from(arc)`"),
                 ("fmt / format!", "`alloc::fmt::format(args)` behind `format!`"),
                 ("vec!", "`vec![]`, `vec![x; n]` (needs `Clone`), `vec![a, b, c]`")], tw=.34)),
    ])
