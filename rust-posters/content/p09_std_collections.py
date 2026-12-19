from .common import *

std_stack = DIAGRAM(
    330,
    nodes={
        "core": dict(x=.01, y=.70, w=.98, h=.27, style="tint", label="core: language support, no allocation, no OS"),
        "alloc": dict(x=.01, y=.38, w=.98, h=.26, style="dark", label="alloc: Box · Vec · String · Rc · Arc · BTreeMap · VecDeque"),
        "std1": dict(x=.01, y=.02, w=.31, h=.30, style="accent", label="I/O & OS\nio · fs · path · env\nprocess · os · ffi"),
        "std2": dict(x=.345, y=.02, w=.31, h=.30, style="accent", label="Concurrency & time\nthread · sync · time\nnet"),
        "std3": dict(x=.68, y=.02, w=.31, h=.30, style="accent", label="Runtime & extras\nHashMap/HashSet · panic\nbacktrace · alloc::System"),
    },
)

POSTER = Poster(
    9, "std I: The Hosted Library, Hash Maps & Printing",
    "What std adds on top of core and alloc, the prelude, HashMap/HashSet and hashing, choosing collections, and the printing macros",
    "std", short="std I", slug="std-collections", crates="std::{collections, hash, fmt, prelude}",
    cards=[
        Card("What std adds", std_stack,
             UL("`std` = `core` + `alloc` + everything that needs an operating system: files, sockets, threads, processes, clocks, environment, randomness for hashing.",
                "Platform-specific extras live under `std::os::{unix, windows, linux, macos, wasi, fd …}` (sheet 12).",
                "Available on tier-1 and most tier-2 targets. Some targets (wasm32-unknown-unknown) have a std whose OS functions return errors or panic."),
             span=2),
        Card("Prelude modules", Tag("prelude"),
             KV([("std::prelude::v1", "base prelude (Edition 2015/2018 also use this)"),
                 ("rust_2021", "adds `TryFrom`, `TryInto`, `FromIterator`"),
                 ("rust_2024", "adds `Future`, `IntoFuture`"),
                 ("custom", "crates often provide `mycrate::prelude::*` for glob import")], tw=.32),
             P("`#![no_implicit_prelude]` turns it off for a module. Sheet 1 lists every prelude name.", size=.9)),
        Card("HashMap<K, V, S = RandomState>", Tag("collections::hash_map"),
             CODE("""
                use std::collections::HashMap;
                let mut stock: HashMap<String, u32> = HashMap::new();
                stock.insert("apple".into(), 3);
                let n = stock.get("apple").copied().unwrap_or(0);  // &str lookup via Borrow
                if let Some(v) = stock.get_mut("apple") { *v += 1; }
                stock.remove("apple");
                let m = HashMap::from([("a", 1), ("b", 2)]);
                for (k, v) in &m { }                     // arbitrary order!
                """),
             TABLE([
                 ["Insert/update", "`insert` (returns old value) `extend` `entry(k)` `try_insert` (unstable)"],
                 ["Read", "`get` `get_key_value` `contains_key` `get_mut` `get_disjoint_mut([k1, k2])` (1.86) `len` `is_empty`"],
                 ["Remove", "`remove` `remove_entry` `retain(p)` `drain()` `extract_if(p)` (1.88) `clear`"],
                 ["Iterate", "`iter` `iter_mut` `keys` `values` `values_mut` `into_keys` `into_values` `into_iter`"],
                 ["Capacity", "`with_capacity` `reserve` `try_reserve` `shrink_to_fit` `capacity`"],
                 ["Hasher", "`with_hasher(s)` `with_capacity_and_hasher` `hasher()`"],
             ], header=["Group", "Methods"], widths=[.22, .78]),
             P("Keys need `Eq + Hash`. Average O(1) for get/insert/remove. Implementation: SwissTable (hashbrown) with SipHash-1-3 keyed by random per-process seeds (`RandomState`), which resists HashDoS.", size=.9)),
        Card("The Entry API", Tag("hash_map::Entry"),
             CODE("""
                let mut counts: HashMap<&str, usize> = HashMap::new();
                for w in text.split_whitespace() {
                    *counts.entry(w).or_insert(0) += 1;
                }
                groups.entry(key).or_default().push(item);       // HashMap<K, Vec<V>>
                cache.entry(id).or_insert_with(|| expensive(id));
                map.entry(k).and_modify(|v| *v += 1).or_insert(1);
                match map.entry(k) {
                    Entry::Occupied(mut o) => { *o.get_mut() += 1; }
                    Entry::Vacant(v) => { v.insert(1); }
                }
                """),
             KV([("or_insert(v) / or_insert_with(f) / or_insert_with_key(f)", "insert if missing, then `&mut V`"),
                 ("or_default()", "insert `V::default()`"),
                 ("and_modify(f)", "update if present"),
                 ("insert_entry(v)", "insert and get an `OccupiedEntry` (1.83)"),
                 ("OccupiedEntry", "`get` `get_mut` `into_mut` `insert` `remove` `remove_entry` `key`")], tw=.5)),
        Card("HashSet<T, S = RandomState>", Tag("collections::hash_set"),
             CODE("""
                let a: HashSet<i32> = [1, 2, 3].into();
                let b: HashSet<i32> = [2, 3, 4].into();
                let common: HashSet<_> = a.intersection(&b).copied().collect();  // {2, 3}
                let all = &a | &b;            // union; also & - ^ on references
                assert!(a.contains(&1) && !a.is_subset(&b));
                let unique: HashSet<char> = "hello".chars().collect();
                """),
             P("Methods: `insert` (returns `bool`) `contains` `remove` `take` `get` `replace` `union` `intersection` `difference` `symmetric_difference` `is_subset` `is_superset` `is_disjoint` `retain` `drain` `extract_if`.", size=.9)),
        Card("Hashing", Tag("hash"),
             KV([("Hash", "`#[derive(Hash)]`; must agree with `Eq`: `a == b` ⇒ `hash(a) == hash(b)`"),
                 ("Hasher", "`write(&[u8])`, `write_u64`, `finish() -> u64`"),
                 ("BuildHasher", "factory for hashers; `hash_one(&x)` (1.71)"),
                 ("RandomState", "default `S` for HashMap; random keys per process"),
                 ("DefaultHasher", "the SipHash hasher behind `RandomState`; algorithm not guaranteed stable"),
                 ("BuildHasherDefault<H>", "use any `H: Default + Hasher`")], tw=.3),
             CODE("""
                use std::hash::{BuildHasher, RandomState};
                let s = RandomState::new();
                let h = s.hash_one("key");
                // faster non-DoS-resistant hashers: rustc-hash (FxHash), ahash, foldhash
                type FastMap<K, V> = HashMap<K, V, BuildHasherDefault<FxHasher>>;
                """)),
        Card("Choosing a collection",
             TABLE([
                 ["Sequence, append at end, index", "`Vec<T>`"],
                 ["Queue / deque (both ends)", "`VecDeque<T>`"],
                 ["Fast lookup by key", "`HashMap<K, V>`"],
                 ["Sorted keys, range queries, deterministic order", "`BTreeMap<K, V>`"],
                 ["Unique values", "`HashSet<T>` / `BTreeSet<T>`"],
                 ["Repeatedly take the largest (or smallest with `Reverse`)", "`BinaryHeap<T>`"],
                 ["Fixed size known at compile time", "`[T; N]`"],
                 ["Shared, immutable after creation", "`Arc<[T]>` / `Rc<str>`"],
                 ["Splice lists in O(1), cursors (rare)", "`LinkedList<T>`"],
             ], header=["Need", "Use"], widths=[.62, .38])),
        Card("Complexity cheat sheet",
             TABLE([
                 ["`Vec`", "O(1)", "O(1)* end / O(n)", "O(n) / O(1) end", "O(n)"],
                 ["`VecDeque`", "O(1)", "O(1)* ends / O(n)", "O(1) ends / O(n)", "O(n)"],
                 ["`LinkedList`", "O(n)", "O(1) ends", "O(1) ends", "O(n)"],
                 ["`HashMap`/`Set`", "—", "O(1)~", "O(1)~", "O(1)~"],
                 ["`BTreeMap`/`Set`", "—", "O(log n)", "O(log n)", "O(log n)"],
                 ["`BinaryHeap`", "—", "O(1)~ push", "O(log n) pop", "peek O(1)"],
             ], header=["Type", "Index", "Insert", "Remove", "Find"], widths=[.24, .12, .23, .23, .18], size=.86),
             P("* amortized   ~ expected (hash quality permitting)", size=.82)),
        Card("Printing & formatting macros", Tag("macros"),
             TABLE([
                 ["`print!` / `println!`", "to stdout (line-buffered, locks per call)"],
                 ["`eprint!` / `eprintln!`", "to stderr (unbuffered)"],
                 ["`format!`", "build a `String`"],
                 ["`write!` / `writeln!`", "into any `fmt::Write` or `io::Write` (returns `Result`)"],
                 ["`format_args!`", "zero-allocation `fmt::Arguments`"],
                 ["`dbg!(expr)`", "prints `[src/main.rs:10:5] expr = value` to stderr and returns the value"],
                 ["`panic!` `assert!` …", "also take format arguments"],
             ], header=["Macro", "Output"], widths=[.34, .66]),
             CODE("""
                let (name, n, pi) = ("Ferris", 7, 3.14159);
                println!("{name} has {n} claws");          // inline captured args
                println!("{0} {0:?} {1:>8.2}", name, pi);   // positional, width, precision
                println!("{:#x} {:08b} {:e}", 255, 5, 1234.5);
                println!("{:<10}|{:^10}|{:>10}", "l", "c", "r");
                println!("{v:#?}");                          // pretty Debug
                let mut out = std::io::stdout().lock();    // lock once for speed
                writeln!(out, "fast")?;
                """),
             P("Full format-spec grammar on sheet 14.", size=.85)),
        Card("Iteration order & determinism",
             UL("`HashMap`/`HashSet` iteration order is unspecified and differs between runs. Sort keys or use `BTreeMap` for reproducible output.",
                "Use a fixed hasher (`BuildHasherDefault<…>`) only for trusted keys.",
                "Preserving insertion order: the `indexmap` crate (not in std).")),
        Card("Collections re-exported by std", Tag("std::collections"),
             P("`Vec` lives at `std::vec` and `String` at `std::string`. `std::collections` exports `HashMap`, `HashSet`, `BTreeMap`, `BTreeSet`, `BinaryHeap`, `LinkedList`, `VecDeque`, submodules (`hash_map`, `btree_map`, `vec_deque`, `binary_heap`, …) with iterator and `Entry` types, plus `TryReserveError`.", size=.92)),
    ])
