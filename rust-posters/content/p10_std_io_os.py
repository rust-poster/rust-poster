from .common import *

io_map = DIAGRAM(
    400,
    nodes={
        "read": dict(x=.01, y=.02, w=.22, h=.22, style="accent", label="Read\nread · read_to_end"),
        "bufread": dict(x=.05, y=.40, w=.18, h=.22, style="accent", label="BufRead\nlines · read_line"),
        "write": dict(x=.77, y=.40, w=.22, h=.22, style="accent", label="Write\nwrite_all · flush"),
        "seek": dict(x=.77, y=.02, w=.22, h=.22, style="accent", label="Seek\nseek · rewind"),
        "file": dict(x=.36, y=.02, w=.28, h=.22, style="dark", label="File · TcpStream\nUnixStream · Cursor<Vec<u8>>"),
        "bufr": dict(x=.30, y=.40, w=.18, h=.22, style="tint", label="BufReader<R>\nStdinLock"),
        "bufw": dict(x=.52, y=.40, w=.18, h=.22, style="tint", label="BufWriter<W>\nLineWriter<W>"),
        "slice": dict(x=.01, y=.78, w=.30, h=.2, style="outline", label="&[u8] · Stdin · Empty\nRepeat · Chain · Take"),
        "vec": dict(x=.69, y=.78, w=.30, h=.2, style="outline", label="Vec<u8> · Stdout · Stderr\nSink · &mut [u8]"),
        "copy": dict(x=.36, y=.78, w=.28, h=.2, style="muted", label="io::copy(&mut r, &mut w)"),
    },
    edges=[("file", "read", "impl"), ("file", "write", "impl", {"start": (1, .8), "end": (0, .2)}),
           ("bufr", "bufread", "impl"), ("bufw", "write", "impl"),
           ("slice", "read", None, {"dashed": True, "start": (.05, 0), "end": (.068, 1)}),
           ("vec", "write", None, {"dashed": True, "start": (.633, 0), "end": (.5, 1)}),
           ("file", "seek", None, {"dashed": True})],
)

POSTER = Poster(
    10, "std II: I/O, Files, Paths, Environment & Processes",
    "Read/Write traits and adapters, standard streams, the filesystem, paths and OS strings, environment variables, spawning processes",
    "std", short="std II", slug="std-io-os", crates="std::{io, fs, path, ffi, env, process}",
    cards=[
        Card("The I/O trait family", io_map,
             P("Write code generically against `impl Read` / `impl Write` and it works with files, sockets, pipes, in-memory buffers and test doubles alike. `&mut R` where `R: Read` is itself `Read`, so `by_ref()` lends a reader temporarily.", size=.9),
             span=2),
        Card("Read", Tag("io::Read"),
             KV([("read(&mut buf) -> usize", "may read fewer bytes; `Ok(0)` = EOF"),
                 ("read_exact(&mut buf)", "fill exactly, or `UnexpectedEof`"),
                 ("read_to_end(&mut vec)", "read everything into a `Vec<u8>`"),
                 ("read_to_string(&mut s)", "everything, validated as UTF-8"),
                 ("bytes() chain(r) take(n)", "adapters"),
                 ("io::read_to_string(r)", "free function returning a `String` (1.65)")], tw=.44)),
        Card("Write", Tag("io::Write"),
             KV([("write(&buf) -> usize", "may write partially"),
                 ("write_all(&buf)", "loop until everything is written"),
                 ("write_fmt / write!", "formatted output"),
                 ("flush()", "push buffered data to the OS"),
                 ("by_ref()", "borrow without consuming")], tw=.4),
             NOTE("`BufWriter` flushes on drop but **ignores errors** there. Call `flush()` (or `into_inner()`) explicitly when errors matter.", label="Gotcha", kind="warn")),
        Card("BufRead & Seek", Tag("io::BufRead · io::Seek"),
             KV([("lines()", "iterator of `io::Result<String>` without newlines"),
                 ("read_line(&mut s)", "appends including `\\n`; returns bytes read"),
                 ("read_until(b, &mut v) split(b)", "byte-delimited reading"),
                 ("skip_until(b)", "discard through a delimiter (1.83)"),
                 ("fill_buf() / consume(n)", "low-level buffer access"),
                 ("seek(SeekFrom::Start(n) | End(-n) | Current(n))", "reposition; returns new offset"),
                 ("rewind() stream_position() seek_relative(n)", "conveniences")], tw=.5)),
        Card("Standard streams", Tag("io::stdin/stdout/stderr"),
             CODE("""
                use std::io::{self, BufRead, Write, IsTerminal};
                let stdin = io::stdin();
                for line in stdin.lock().lines() {      // stdin.lines() also works
                    let line = line?;
                }
                let mut name = String::new();
                io::stdin().read_line(&mut name)?;
                let mut out = io::BufWriter::new(io::stdout().lock());
                writeln!(out, "hello")?;
                if io::stdout().is_terminal() { /* colours */ }     // (1.70)
                """),
             P("Also: `io::empty()`, `io::sink()`, `io::repeat(b)`, `io::pipe()` (anonymous pipe, 1.87), `io::copy`, `io::Cursor<T>` for in-memory seeking.", size=.88)),
        Card("io::Error", Tag("io::Error · ErrorKind"),
             KV([("kind()", "`NotFound` `PermissionDenied` `AlreadyExists` `WouldBlock` `TimedOut` `Interrupted` `UnexpectedEof` `InvalidInput` `InvalidData` `BrokenPipe` `ConnectionRefused` `AddrInUse` `Unsupported` `OutOfMemory` `IsADirectory` `DirectoryNotEmpty` `ReadOnlyFilesystem` `StorageFull` `Other` …"),
                 ("raw_os_error()", "`errno` / `GetLastError` code"),
                 ("Error::new(kind, e) / Error::other(e)", "wrap any error (`other` 1.74)"),
                 ("io::Result<T>", "alias for `Result<T, io::Error>`")], tw=.34),
             P("`ErrorKind` is `#[non_exhaustive]`: always include a `_` arm.", size=.85)),
        Card("std::fs: files", Tag("fs"),
             CODE("""
                use std::fs::{self, File, OpenOptions};
                let text = fs::read_to_string("in.txt")?;            // whole file
                let bytes = fs::read("img.png")?;
                fs::write("out.txt", b"data")?;                      // create/truncate
                let f = File::open("in.txt")?;                       // read-only
                let reader = std::io::BufReader::new(f);
                let mut log = OpenOptions::new().append(true).create(true).open("app.log")?;
                let new = File::create_new("lock")?;                 // fails if exists (1.77)
                """),
             TABLE([
                 ["`File::open` / `create` / `create_new`", "read-only / write+truncate / exclusive create"],
                 ["`OpenOptions`", "`read` `write` `append` `truncate` `create` `create_new`"],
                 ["`f.metadata()` `f.set_len(n)` `f.sync_all()`", "size, truncate, fsync"],
                 ["`f.lock()` `lock_shared` `try_lock` `unlock`", "advisory file locks (1.89)"],
                 ["`f.set_permissions` `set_times` `set_modified`", "attributes"],
             ], header=["API", "Purpose"], widths=[.5, .5])),
        Card("std::fs: directories & metadata", Tag("fs"),
             KV([("read_dir(p)", "iterator of `DirEntry` (`path()`, `file_name()`, `file_type()`, `metadata()`)"),
                 ("create_dir / create_dir_all", "mkdir / mkdir -p"),
                 ("remove_file / remove_dir / remove_dir_all", "delete"),
                 ("copy(a, b) rename(a, b)", "copy contents / atomic move on same FS"),
                 ("hard_link soft_link read_link", "links (`os::unix::fs::symlink`)"),
                 ("metadata / symlink_metadata", "`len` `is_file` `is_dir` `is_symlink` `modified` `created` `permissions`"),
                 ("canonicalize(p)", "absolute path with symlinks resolved"),
                 ("exists(p)", "`io::Result<bool>` (1.81); distinguishes errors from absence"),
                 ("set_permissions / set_times {1.99}", "change attributes; `set_times_nofollow` too")], tw=.42),
             CODE("""
                for entry in fs::read_dir(".")? {
                    let e = entry?;
                    if e.file_type()?.is_file() { println!("{}", e.path().display()); }
                }
                """)),
        Card("Paths", Tag("path"),
             CODE("""
                use std::path::{Path, PathBuf};
                let p = Path::new("/srv/data/report.tar.gz");
                p.parent();          // Some("/srv/data")
                p.file_name();       // Some("report.tar.gz")
                p.file_stem();       // Some("report.tar")
                p.extension();       // Some("gz")
                let mut q = PathBuf::from("/srv");
                q.push("logs"); q.set_extension("txt");
                let r = Path::new("a").join("b").join("c.rs");
                println!("{}", r.display());           // Paths aren't Display
                """),
             KV([("Path / PathBuf", "borrowed / owned, like `str` / `String`; built on `OsStr`"),
                 ("components() ancestors() iter()", "walk the parts"),
                 ("starts_with strip_prefix is_absolute is_relative has_root", "queries"),
                 ("with_file_name with_extension", "derived paths"),
                 ("to_str() to_string_lossy()", "may not be UTF-8!"),
                 ("std::path::absolute(p)", "absolute without touching symlinks (1.79)"),
                 ("MAIN_SEPARATOR", "`/` or `\\\\`; `Path` accepts both on Windows")], tw=.44)),
        Card("OS strings & C strings", Tag("ffi"),
             TABLE([
                 ["`OsStr` / `OsString`", "native platform strings (Unix bytes, Windows WTF-8 view of UTF-16)", "`to_str()` `to_string_lossy()` `into_string()` `as_encoded_bytes()` (1.74) `display()` (1.87)"],
                 ["`CStr` / `CString`", "NUL-terminated byte strings for C", "`c\"lit\"` `CString::new(v)?` `as_ptr()` `to_str()` `from_ptr` (unsafe)"],
             ], header=["Type", "Represents", "Key API"], widths=[.22, .38, .40]),
             P("Unix: `std::os::unix::ffi::OsStrExt::as_bytes`. Windows: `OsStrExt::encode_wide` / `OsStringExt::from_wide`.", size=.88)),
        Card("std::env", Tag("env"),
             KV([("args() / args_os()", "command-line arguments; first is the program"),
                 ("var(k) / var_os(k)", "`Result<String, VarError>` / `Option<OsString>`"),
                 ("vars()", "iterator of all variables"),
                 ("set_var / remove_var", "**unsafe** in Edition 2024 (not thread-safe on POSIX)"),
                 ("current_dir() / set_current_dir(p)", "working directory"),
                 ("current_exe()", "path to this executable"),
                 ("home_dir() temp_dir()", "well-known directories"),
                 ("split_paths / join_paths", "`PATH`-style lists"),
                 ("consts::OS ARCH FAMILY", "`\"linux\"`, `\"x86_64\"`, `\"unix\"` …")], tw=.38),
             CODE("""
                let args: Vec<String> = std::env::args().skip(1).collect();
                let port: u16 = std::env::var("PORT").ok()
                    .and_then(|s| s.parse().ok()).unwrap_or(8080);
                const VERSION: &str = env!("CARGO_PKG_VERSION"); // compile time
                """)),
        Card("std::process", Tag("process"),
             CODE("""
                use std::process::{Command, Stdio};
                let out = Command::new("git").args(["log", "-1", "--oneline"])
                    .current_dir("/repo").env("GIT_PAGER", "cat")
                    .output()?;                          // wait + capture
                if out.status.success() { print!("{}", String::from_utf8_lossy(&out.stdout)); }

                let mut child = Command::new("sort").stdin(Stdio::piped())
                    .stdout(Stdio::piped()).spawn()?;     // run concurrently
                child.stdin.take().unwrap().write_all(b"b\\na\\n")?;
                let sorted = child.wait_with_output()?;
                """),
             KV([("Command", "`arg` `args` `env` `env_remove` `env_clear` `current_dir` `stdin`/`stdout`/`stderr`"),
                 ("run it", "`status()` (inherit IO), `output()` (capture), `spawn()` → `Child`"),
                 ("Child", "`wait` `try_wait` `kill` `id` `wait_with_output`; `stdin`/`stdout`/`stderr` fields"),
                 ("Stdio", "`inherit()` `piped()` `null()`, or from a `File`"),
                 ("ExitStatus", "`success()` `code()`; Unix `signal()` via `ExitStatusExt`"),
                 ("exit(code) / abort()", "terminate now; **destructors do not run**"),
                 ("ExitCode / Termination", "return `ExitCode::from(2)` or `Result` from `main`"),
                 ("id()", "current process ID")], tw=.26),
             P("No shell is involved: arguments are passed verbatim (no globbing or quoting issues). Use `Command::new(\"sh\").arg(\"-c\")` only when you need a shell.", size=.88)),
        Card("Error-handling patterns for I/O",
             CODE("""
                fn load(p: &Path) -> io::Result<Config> {
                    let s = fs::read_to_string(p).map_err(|e| {
                        io::Error::new(e.kind(), format!("{}: {e}", p.display()))
                    })?;
                    parse(&s).map_err(io::Error::other)
                }
                match File::open(p) {
                    Err(e) if e.kind() == io::ErrorKind::NotFound => create_default(p),
                    r => r,
                }
                """)),
    ])
