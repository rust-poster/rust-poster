from .common import *

POSTER = Poster(
    12, "std IV: Networking, Time, Platform & Runtime",
    "TCP/UDP sockets, clocks, OS-specific extensions, panics and backtraces, errors, allocators, float math and program startup",
    "std", short="std IV", slug="std-platform", crates="std::{net, time, os, panic, backtrace, error, alloc, f64}",
    cards=[
        Card("TCP", Tag("net"),
             CODE("""
                use std::io::{BufRead, BufReader, Write};
                use std::net::{TcpListener, TcpStream};
                let listener = TcpListener::bind("127.0.0.1:7878")?;
                for stream in listener.incoming() {
                    let mut s = stream?;
                    std::thread::spawn(move || {
                        let mut line = String::new();
                        BufReader::new(&s).read_line(&mut line).ok();
                        s.write_all(line.as_bytes()).ok();         // echo
                    });
                }
                let mut c = TcpStream::connect(("example.com", 80))?;
                c.set_read_timeout(Some(Duration::from_secs(5)))?;
                """),
             KV([("TcpListener", "`bind` `accept` `incoming` `local_addr` `set_nonblocking` `set_ttl`"),
                 ("TcpStream", "`connect` `connect_timeout` `peer_addr` `shutdown(Shutdown::Write)` `try_clone` `set_nodelay` `set_read_timeout` `set_write_timeout` `peek`"),
                 ("Read / Write", "`&TcpStream` implements both, so one socket can be read and written from two threads")], tw=.26)),
        Card("UDP & addresses", Tag("net"),
             CODE("""
                let sock = UdpSocket::bind("0.0.0.0:0")?;
                sock.send_to(b"ping", "10.0.0.5:9000")?;
                let mut buf = [0u8; 1500];
                let (n, from) = sock.recv_from(&mut buf)?;
                let ip: IpAddr = "::1".parse()?;
                let addr = SocketAddr::new(ip, 8080);
                for a in ("localhost", 443).to_socket_addrs()? { }   // DNS lookup
                """),
             KV([("UdpSocket", "`bind` `send_to` `recv_from` `connect` + `send`/`recv` `set_broadcast` `join_multicast_v4/v6` `peek_from`"),
                 ("IpAddr / Ipv4Addr / Ipv6Addr", "`is_loopback` `is_private` `is_multicast` `octets` `to_canonical` `LOCALHOST` `UNSPECIFIED`"),
                 ("SocketAddr", "`ip()` `port()` `set_port()`; V4/V6 variants"),
                 ("ToSocketAddrs", "anything resolvable: `\"host:port\"`, `(host, port)`, `SocketAddr`")], tw=.34),
             P("std offers blocking sockets only. For async networking, TLS or HTTP use crates (`tokio`, `rustls`, `reqwest`, `hyper`). Unix-domain sockets: `std::os::unix::net`.", size=.86)),
        Card("Time", Tag("time"),
             CODE("""
                use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};
                let start = Instant::now();
                work();
                println!("took {:?}", start.elapsed());           // e.g. 12.3ms
                let secs = SystemTime::now().duration_since(UNIX_EPOCH)?.as_secs();
                let deadline = Instant::now() + Duration::from_millis(250);
                std::thread::sleep(Duration::from_secs_f64(0.5));
                """),
             KV([("Instant", "monotonic clock for measuring: `now` `elapsed` `duration_since` `checked_add` `saturating_duration_since`"),
                 ("SystemTime", "wall clock (can jump): `now` `UNIX_EPOCH` `duration_since` → `Result<_, SystemTimeError>`"),
                 ("Duration", "span: `from_secs/millis/micros/nanos` `as_secs_f64` `as_millis` `mul_f64` `checked_sub` `ZERO` `MAX`")], tw=.22),
             P("No calendar, time zones or formatting in std. Use `chrono`, `time` or `jiff`.", size=.86)),
        Card("Platform extensions", Tag("os"),
             TABLE([
                 ["`os::unix::fs`", "`PermissionsExt` (mode), `MetadataExt` (uid, ino…), `OpenOptionsExt`, `DirBuilderExt`, `symlink`, `chown`"],
                 ["`os::unix::process`", "`CommandExt` (`exec`, `uid`, `gid`, `pre_exec`, `process_group`), `ExitStatusExt` (`signal`)"],
                 ["`os::unix::net`", "`UnixStream`, `UnixListener`, `UnixDatagram`, `SocketAddr`"],
                 ["`os::unix::ffi`", "`OsStrExt::as_bytes`, `OsStringExt::from_vec`"],
                 ["`os::fd`", "`OwnedFd`, `BorrowedFd<'a>`, `AsFd`, `AsRawFd`, `FromRawFd`, `IntoRawFd` (I/O safety, 1.63)"],
                 ["`os::windows::*`", "`OwnedHandle`, `AsHandle`, `RawSocket`, `OsStrExt::encode_wide`, `CommandExt::creation_flags`, `show_window` {1.100}, `FileExt::seek_read`"],
                 ["`os::linux` / `os::macos` / `os::android`", "`MetadataExt`, Linux `pidfd` (unstable) …"],
                 ["`os::wasi`", "WASI-specific file and socket extensions"],
                 ["`os::raw`", "C type aliases (prefer `core::ffi`)"],
             ], header=["Module", "Highlights"], widths=[.3, .7]),
             CODE("""
                #[cfg(unix)]
                {
                    use std::os::unix::fs::PermissionsExt;
                    fs::set_permissions("run.sh", fs::Permissions::from_mode(0o755))?;
                }
                """)),
        Card("Panics", Tag("panic"),
             KV([("catch_unwind(f)", "run `f`; turn a panic into `Err(Box<dyn Any + Send>)` (not for control flow)"),
                 ("resume_unwind(payload)", "re-raise without calling the hook"),
                 ("set_hook(Box<dyn Fn(&PanicHookInfo)>)", "custom reporting; `take_hook()` restores the default"),
                 ("PanicHookInfo", "`payload()`, `location()` (renamed from `PanicInfo` in 1.81)"),
                 ("panic_any(v)", "panic with an arbitrary payload"),
                 ("AssertUnwindSafe(x)", "assert unwind safety for `catch_unwind` closures"),
                 ("Location::caller()", "with `#[track_caller]`")], tw=.42),
             UL("`panic = \"abort\"` (Cargo profile) aborts instead of unwinding; `catch_unwind` then cannot catch.",
                "A panic while already panicking aborts. Panics across `extern \"C\"` abort; use `\"C-unwind\"` to propagate.",
                "Default hook prints the message and location; `RUST_BACKTRACE=1` adds a backtrace.")),
        Card("Backtraces", Tag("backtrace"),
             CODE("""
                use std::backtrace::Backtrace;
                let bt = Backtrace::capture();   // honours RUST_BACKTRACE
                println!("{bt}");
                let always = Backtrace::force_capture();
                """),
             P("`status()` tells you whether it was captured (`Captured`, `Disabled`, `Unsupported`). Include one in your error types for debugging.", size=.88)),
        Card("Errors in applications", Tag("error"),
             CODE("""
                type BoxErr = Box<dyn std::error::Error + Send + Sync>;
                type Result<T> = std::result::Result<T, BoxErr>;
                fn main() -> Result<()> {
                    let cfg = load()?;               // any Error converts into the Box
                    Ok(())
                }
                // walk the cause chain
                let mut cur: Option<&dyn Error> = Some(&err);
                while let Some(e) = cur {
                    eprintln!("caused by: {e}");
                    cur = e.source();
                }
                """),
             UL("`Box<dyn Error>` has `From<&str>` and `From<String>`: `return Err(\"bad input\".into())`.",
                "`err.downcast_ref::<io::Error>()` recovers concrete types.",
                "`main` returning `Err` prints its `Debug` and exits with status 1.")),
        Card("Global allocator", Tag("alloc"),
             CODE("""
                use std::alloc::{GlobalAlloc, Layout, System};
                struct Counting;
                unsafe impl GlobalAlloc for Counting {
                    unsafe fn alloc(&self, l: Layout) -> *mut u8 {
                        unsafe { System.alloc(l) }
                    }
                    unsafe fn dealloc(&self, p: *mut u8, l: Layout) {
                        unsafe { System.dealloc(p, l) }
                    }
                }
                #[global_allocator]
                static A: Counting = Counting;   // or mimalloc, jemalloc
                """),
             P("`System` is the platform allocator (malloc / HeapAlloc). The `Allocator` trait {1.100} adds per-collection allocators on top.", size=.88)),
        Card("Float math (f32 / f64)", Tag("f32 · f64"),
             TABLE([
                 ["Roots & powers", "`sqrt` `cbrt` `powi(i32)` `powf(f64)` `exp` `exp2` `exp_m1` `hypot`"],
                 ["Logs", "`ln` `log10` `log2` `log(base)` `ln_1p`"],
                 ["Trig", "`sin` `cos` `tan` `asin` `acos` `atan` `atan2` `sin_cos` `sinh` `cosh` `tanh` …"],
                 ["Rounding", "`floor` `ceil` `round` `round_ties_even` `trunc` `fract`"],
                 ["Misc", "`abs` `signum` `mul_add` `rem_euclid` `div_euclid` `clamp` `min` `max` `copysign` `recip`"],
                 ["Inspection", "`is_nan` `is_infinite` `is_finite` `is_sign_negative` `total_cmp` `to_bits` `classify`"],
             ], header=["Group", "Methods"], widths=[.22, .78]),
             UL("Results of transcendental functions may differ slightly across platforms.",
                "`0.1 + 0.2 != 0.3`: compare with a tolerance, or use integers/decimals for money.",
                "Parse: `\"3.14\".parse::<f64>()`; format: `{:.3}`, `{:e}`.")),
        Card("Program startup & shutdown",
             UL("Before `main`: std sets up args, stack-overflow guard pages and ignores `SIGPIPE` on Unix (writes return `BrokenPipe` instead of killing the process).",
                "`main` may return `()`, `Result<(), E: Debug>`, `ExitCode`, or anything implementing `Termination`.",
                "Returning from `main` runs destructors of locals; `process::exit` does not. Stdout is flushed either way.",
                "`#![no_main]` lets you supply the entry point yourself (embedded, custom runtimes).",
                "`#![windows_subsystem = \"windows\"]` hides the console window for GUI apps.")),
        Card("Feature detection & SIMD", Tag("arch"),
             CODE("""
                #[cfg(target_arch = "x86_64")]
                if is_x86_feature_detected!("avx2") {
                    unsafe { sum_avx2(&data) }  // #[target_feature(enable = "avx2")]
                } else { sum_scalar(&data) }
                """),
             P("Runtime detection macros: `is_x86_feature_detected!`, `is_aarch64_feature_detected!`, `is_riscv_feature_detected!` (1.78) and others. Intrinsics in `std::arch::*`; portable `std::simd` is nightly.", size=.88)),
        Card("Platform support tiers",
             TABLE([["Tier 1", "guaranteed to build and pass tests", "`x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `aarch64-apple-darwin`, `x86_64-pc-windows-msvc`, `aarch64-pc-windows-msvc` (1.91), `i686-pc-windows-msvc`, `i686-unknown-linux-gnu`, `x86_64-pc-windows-gnu`"],
                    ["Tier 2", "guaranteed to build (some with host tools)", "`x86_64-apple-darwin` (since 1.90), musl, Android, iOS, FreeBSD, `wasm32-wasip1/p2`, `wasm32-unknown-unknown`, many embedded `thumbv*`/`riscv*` (no_std)"],
                    ["Tier 3", "community-maintained", "build from source with `-Zbuild-std`"]],
                   header=["Tier", "Promise", "Examples"], widths=[.12, .3, .58], size=.86),
             P("Run `rustup target list` and `rustc --print target-list` for the full set.", size=.85)),
        Card("Other std-only items",
             KV([("std::ascii", "`AsciiExt` (deprecated); ASCII helpers live on `u8`/`char`/`str`"),
                 ("std::random", "OS randomness for `RandomState` (public API unstable). Use the `rand`/`getrandom` crates"),
                 ("std::io::IsTerminal", "tty detection"),
                 ("std::thread::available_parallelism", "CPU count"),
                 ("std::fs::File::lock", "advisory locking (1.89)")], tw=.4)),
    ])
