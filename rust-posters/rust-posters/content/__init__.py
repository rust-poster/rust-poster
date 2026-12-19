"""Poster content. One module per sheet; order here = series order."""

SERIES_MODULES = [
    "p01_overview",
    "p02_lang_basics",
    "p03_ownership",
    "p04_types_traits",
    "p05_advanced_lang",
    "p06_core_foundations",
    "p07_core_data",
    "p08_alloc",
    "p09_std_collections",
    "p10_std_io_os",
    "p11_std_concurrency",
    "p12_std_platform",
    "p13_procmacro_test",
    "p14_ref_traits_fmt",
    "p15_ref_index",
]

RUST_VERSION = "1.100"

META = {
    "series": "Rust Language & Standard Library",
    "version_line": "Reflects stable Rust 1.100 (Nov 2026), Edition 2024",
    "footer_left": ("Reflects stable Rust 1.100 (released 12 Nov 2026) and Edition 2024.  A small “1.95+” badge marks the stable release that added an item.  "
                    "Set in Inter and JetBrains Mono (SIL Open Font License 1.1)."),
    "footer_right": ("Independent study aid, not an official Rust Project publication. Rust and the Rust logo are trademarks of the Rust Foundation.  "
                     "Authoritative docs: doc.rust-lang.org"),
    "license": {
        "badge": "CC0 1.0",
        "url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "text": ("Public domain: to the extent possible under law, the author has dedicated these posters to the public domain "
                 "under CC0 1.0 Universal. Anyone may copy, modify, print, distribute and use them, even commercially, without "
                 "asking permission or giving credit.  creativecommons.org/publicdomain/zero/1.0  "
                 "(Embedded Inter and JetBrains Mono fonts remain under the SIL OFL 1.1.)"),
    },
}
