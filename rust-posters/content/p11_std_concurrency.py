from .common import *

chan = DIAGRAM(
    250,
    nodes={
        "p1": dict(x=.01, y=.04, w=.25, h=.26, style="tint", label="Sender<T>\nthread A"),
        "p2": dict(x=.01, y=.37, w=.25, h=.26, style="tint", label="Sender<T>\nthread B (clone)"),
        "p3": dict(x=.01, y=.70, w=.25, h=.26, style="tint", label="SyncSender<T>\nbounded"),
        "q": dict(x=.40, y=.28, w=.26, h=.44, style="dark", label="channel queue\nFIFO, unbounded\nor bounded(n)"),
        "c": dict(x=.78, y=.30, w=.21, h=.40, style="accent", label="Receiver<T>\nrecv · iter"),
    },
    edges=[("p1", "q", "send", {"end": (0, .2), "side": 1}), ("p2", "q", "send", {"at": (.31, .435)}),
           ("p3", "q", "send", {"end": (0, .8), "side": -1}), ("q", "c", "recv")],
)

POSTER = Poster(
    11, "std III: Threads & Synchronization",
    "OS threads, scoped threads, thread-locals, locks, condition variables, one-time initialization, channels and atomics",
    "std", short="std III", slug="std-concurrency", crates="std::{thread, sync}",
    cards=[
        Card("Spawning threads", Tag("thread"),
             CODE("""
                use std::thread;
                let handle = thread::spawn(move || {
                    expensive_work()                      // closure must be 'static + Send
                });
                let result = handle.join().expect("worker panicked");

                let h = thread::Builder::new()
                    .name("io-worker".into()).stack_size(4 << 20)
                    .spawn(|| { /* … */ })?;
                """),
             KV([("spawn(f) -> JoinHandle<T>", "start an OS thread"),
                 ("JoinHandle", "`join()` → `Result<T, Box<dyn Any + Send>>`, `is_finished()`, `thread()`"),
                 ("current()", "`Thread`: `name()`, `id()`, `unpark()`"),
                 ("sleep(d)", "block this thread for a duration"),
                 ("park() / park_timeout(d)", "wait for `unpark`; may wake spuriously"),
                 ("yield_now()", "hint to the scheduler"),
                 ("available_parallelism()", "number of CPUs usable by the process")], tw=.4),
             P("The main thread exiting ends the process. Unjoined threads are killed.", size=.88)),
        Card("Scoped threads (1.63)", Tag("thread::scope"),
             CODE("""
                let mut data = vec![1, 2, 3, 4];
                let (left, right) = data.split_at_mut(2);
                thread::scope(|s| {
                    s.spawn(|| left.iter_mut().for_each(|x| *x *= 2));
                    s.spawn(|| right.iter_mut().for_each(|x| *x += 1));
                });                                       // all joined here
                println!("{data:?}");                      // [2, 4, 4, 5]
                """),
             P("Scoped threads may borrow from the stack because the scope guarantees they finish first: no `Arc` and no `'static` needed.", size=.9)),
        Card("Thread-local storage", Tag("thread_local!"),
             CODE("""
                use std::cell::{Cell, RefCell};
                thread_local! {
                    static COUNTER: Cell<u32> = const { Cell::new(0) };
                    static BUF: RefCell<Vec<u8>> = RefCell::new(Vec::new());
                }
                COUNTER.set(COUNTER.get() + 1);           // LocalKey<Cell<T>> helpers
                BUF.with_borrow_mut(|b| b.push(1));
                """),
             P("`LocalKey::with(|v| …)` is the general accessor; `set`, `get`, `take`, `replace`, `with_borrow`, `with_borrow_mut` are shortcuts (1.73).", size=.88)),
        Card("Arc<Mutex<T>>: shared mutable state", Tag("sync::Mutex"),
             CODE("""
                use std::sync::{Arc, Mutex};
                let counter = Arc::new(Mutex::new(0));
                let handles: Vec<_> = (0..8).map(|_| {
                    let c = Arc::clone(&counter);
                    thread::spawn(move || { *c.lock().unwrap() += 1; })
                }).collect();
                for h in handles { h.join().unwrap(); }
                assert_eq!(*counter.lock().unwrap(), 8);
                """),
             KV([("lock()", "blocks; returns `LockResult<MutexGuard<T>>`"),
                 ("try_lock()", "non-blocking; `TryLockError::WouldBlock`"),
                 ("into_inner() / get_mut()", "no locking needed when you own it or hold `&mut`"),
                 ("MutexGuard", "`Deref`/`DerefMut` to `T`; unlocks on drop"),
                 ("is_poisoned() / clear_poison()", "poisoning: a thread panicked while holding the lock")], tw=.38),
             NOTE("Keep critical sections short; never hold a guard across `.await` or while calling unknown code. Drop guards explicitly with `drop(guard)` to unlock early.", label="Tip", kind="tip")),
        Card("RwLock, Condvar, Barrier", Tag("sync"),
             KV([("RwLock<T>", "many readers (`read()`) or one writer (`write()`); poisoning like `Mutex`"),
                 ("Condvar", "`wait(guard)`, `wait_while(guard, pred)`, `wait_timeout`, `notify_one`, `notify_all`"),
                 ("Barrier", "`Barrier::new(n).wait()` blocks until n threads arrive"),
                 ("Exclusive<T>, ReentrantLock, nonpoison::Mutex", "unstable")], tw=.38),
             CODE("""
                let pair = Arc::new((Mutex::new(false), Condvar::new()));
                // waiter:
                let (lock, cv) = &*pair;
                let _ready = cv.wait_while(lock.lock().unwrap(), |r| !*r).unwrap();
                // notifier:
                *lock.lock().unwrap() = true; cv.notify_all();
                """)),
        Card("One-time & lazy initialization", Tag("sync::OnceLock · LazyLock"),
             CODE("""
                use std::sync::{LazyLock, OnceLock};
                static CONFIG: OnceLock<Config> = OnceLock::new();
                fn config() -> &'static Config { CONFIG.get_or_init(load_config) }

                static RE: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"\\d+").unwrap());
                if RE.is_match(s) { }                        // initialized on first use

                static INIT: std::sync::Once = std::sync::Once::new();
                INIT.call_once(|| setup_logging());
                """),
             KV([("OnceLock<T> (1.70)", "`get` `set` `get_or_init` `take` `into_inner`"),
                 ("LazyLock<T, F> (1.80)", "`Deref` triggers init; `LazyLock::force`"),
                 ("Once", "`call_once`, `is_completed`; `Default` {1.100}")], tw=.36),
             P("These replace the `lazy_static` and `once_cell` crates for most uses.", size=.88)),
        Card("Channels (mpsc)", Tag("sync::mpsc"), chan,
             CODE("""
                use std::sync::mpsc;
                let (tx, rx) = mpsc::channel::<Job>();         // unbounded
                for id in 0..4 {
                    let tx = tx.clone();
                    thread::spawn(move || tx.send(Job::new(id)).unwrap());
                }
                drop(tx);                                      // close: rx.iter() then ends
                for job in rx { job.run(); }
                let (stx, srx) = mpsc::sync_channel(16);       // bounded, backpressure
                """),
             KV([("send(v)", "`Err` if receiver dropped"), ("recv()", "blocks; `Err` when all senders are gone"),
                 ("try_recv() / recv_timeout(d)", "non-blocking / bounded wait"),
                 ("iter() / try_iter()", "drain messages"),
                 ("sync_channel(0)", "rendezvous channel")], tw=.38),
             P("Multi-producer, single consumer. `std::sync::mpmc` exists on nightly; crossbeam-channel and flume offer more features.", size=.85)),
        Card("Atomics for counters & flags", Tag("sync::atomic"),
             CODE("""
                use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering::*};
                static HITS: AtomicUsize = AtomicUsize::new(0);
                HITS.fetch_add(1, Relaxed);                  // statistics: Relaxed is enough
                let stop = Arc::new(AtomicBool::new(false));
                while !stop.load(Acquire) { work(); }        // pairs with store(true, Release)
                let _ = HITS.compare_exchange(5, 0, AcqRel, Acquire);
                """),
             P("Rule of thumb: `Relaxed` for independent counters, `Release` on the publishing store and `Acquire` on the observing load, `SeqCst` when in doubt. Full API on sheet 7.", size=.88)),
        Card("Choosing a primitive",
             TABLE([
                 ["Hand data to another thread", "move it into the closure, or send it on a channel"],
                 ["Share read-only data", "`Arc<T>`, or `&T` with scoped threads, or a `static`"],
                 ["Share mutable data", "`Arc<Mutex<T>>`, `Arc<RwLock<T>>`"],
                 ["Counters and flags", "`AtomicUsize`, `AtomicBool`"],
                 ["Initialize a global once", "`OnceLock`, `LazyLock`"],
                 ["Wait for a condition", "`Condvar` + `Mutex`, or a channel"],
                 ["Fan out work, join results", "`thread::scope`; or the `rayon` crate"],
                 ["Thousands of I/O-bound tasks", "async runtime instead of threads"],
             ], header=["Need", "Use"], widths=[.42, .58])),
        Card("Send/Sync in practice",
             TABLE([
                 ["`Rc<T>`", "✗", "✗", "use `Arc<T>`"],
                 ["`RefCell<T>`", "✓", "✗", "use `Mutex<T>`/`RwLock<T>`"],
                 ["`Cell<T>`", "✓", "✗", "use atomics"],
                 ["`MutexGuard<T>`", "✗", "✓", "unlock before moving"],
                 ["`*mut T`", "✗", "✗", "wrap + `unsafe impl Send`"],
                 ["`Arc<Mutex<T>>`", "✓", "✓", "`T: Send`"],
             ], header=["Type", "Send", "Sync", "Thread-safe alternative"], widths=[.3, .12, .12, .46]),
             P("`thread::spawn` requires `F: Send + 'static` and `T: Send`. The compiler error names the offending type.", size=.88)),
        Card("Deadlocks & pitfalls",
             UL("Lock ordering: always acquire multiple locks in the same global order.",
                "`let x = m.lock().unwrap().field;` drops the guard at the end of the statement, but `if let` / `match` on a guard can hold it for the whole block (Edition 2024 shortens `if let` scopes).",
                "Re-locking a `Mutex` on the same thread deadlocks (or panics); std's `Mutex` is not reentrant.",
                "Poisoning: decide whether to `unwrap()` (propagate the panic) or recover with `into_inner()` on the error.",
                "Spinning without `hint::spin_loop()` or a `Condvar` wastes CPU.")),
        Card("Threads vs async",
             TABLE([["Unit", "OS thread (~8 MiB virtual stack by default)", "task (a few hundred bytes)"],
                    ["Scheduling", "preemptive, by the kernel", "cooperative, at `.await`"],
                    ["Good for", "CPU-bound work, blocking APIs", "many concurrent I/O waits"],
                    ["In std?", "yes (`std::thread`)", "traits only; executor from a crate"]],
                   header=["", "Threads", "Async tasks"], widths=[.2, .44, .36]),
             P("Bridge them with `spawn_blocking`-style helpers from your runtime. `RUST_MIN_STACK` sets the default stack size for spawned threads.", size=.85)),
    ])
