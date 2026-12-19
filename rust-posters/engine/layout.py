"""
Poster layout engine: measures text with the real font metrics and writes
SVG with live <text> elements (no outlines), so text stays editable in the
SVG and in the PDF rendered from it.

Content model (see content/*.py):
    Poster(number, title, subtitle, group, cards=[Card(...), ...])
    Card(title, *blocks, span=1, tag=None)
    Blocks: P, UL, CODE, KV, TABLE, H, NOTE, DIAGRAM, SPACER

Inline markup inside any text:
    `code`      monospace
    **bold**    bold
    *italic*    italic
    {1.95}      "since Rust 1.95" version badge
"""
from __future__ import annotations

import math
import re
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.ttLib import TTFont
from pygments.lexers import RustLexer, TOMLLexer, BashLexer, TextLexer
from pygments.token import Token

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "fonts"

# ----------------------------------------------------------------- fonts ---
# key: (css family, weight, style, file, fallback stack)
SANS_FALLBACK = "'Inter', 'Helvetica Neue', Arial, sans-serif"
DISP_FALLBACK = "'Inter Display', 'Inter', 'Helvetica Neue', Arial, sans-serif"
MONO_FALLBACK = "'JetBrains Mono NL', 'JetBrains Mono', 'DejaVu Sans Mono', monospace"
FONTS = {
    "sans":    ("Inter", 400, "normal", "Inter-Regular.otf", SANS_FALLBACK),
    "sans-i":  ("Inter", 400, "italic", "Inter-Italic.otf", SANS_FALLBACK),
    "sans-m":  ("Inter", 500, "normal", "Inter-Medium.otf", SANS_FALLBACK),
    "sans-sb": ("Inter", 600, "normal", "Inter-SemiBold.otf", SANS_FALLBACK),
    "sans-b":  ("Inter", 700, "normal", "Inter-Bold.otf", SANS_FALLBACK),
    "sans-xb": ("Inter", 800, "normal", "Inter-ExtraBold.otf", SANS_FALLBACK),
    "disp":    ("Inter Display", 800, "normal", "InterDisplay-ExtraBold.otf", DISP_FALLBACK),
    "disp-sb": ("Inter Display", 600, "normal", "InterDisplay-SemiBold.otf", DISP_FALLBACK),
    "mono":    ("JetBrains Mono NL", 400, "normal", "JetBrainsMonoNL-Regular.ttf", MONO_FALLBACK),
    "mono-b":  ("JetBrains Mono NL", 700, "normal", "JetBrainsMonoNL-Bold.ttf", MONO_FALLBACK),
    "mono-i":  ("JetBrains Mono NL", 400, "italic", "JetBrainsMonoNL-Italic.ttf", MONO_FALLBACK),
}


class _Metrics:
    def __init__(self, path):
        f = TTFont(path)
        self.upem = f["head"].unitsPerEm
        self.cmap = f.getBestCmap()
        self.hmtx = f["hmtx"].metrics
        self.cache = {}
        self.default = self.hmtx[self.cmap.get(ord("n"))][0]

    def width(self, s, size):
        tot = 0
        c = self.cache
        for ch in s:
            w = c.get(ch)
            if w is None:
                g = self.cmap.get(ord(ch))
                w = self.hmtx[g][0] if g is not None else self.default
                c[ch] = w
            tot += w
        return tot * size / self.upem


_METRICS = {}


def metrics(key):
    m = _METRICS.get(key)
    if m is None:
        m = _METRICS[key] = _Metrics(FONT_DIR / FONTS[key][3])
    return m


def tw(s, key, size):
    """Text width in points (1.5% safety margin for kerning/hinting)."""
    return metrics(key).width(s, size) * 1.015


def font_attrs(key, size, fill):
    fam, wt, st, _, stack = FONTS[key]
    return f'font-family="{stack}" font-weight="{wt}" font-style="{st}" font-size="{size:.2f}" fill="{fill}"'


def text_el(x, y, s, key, size, fill, anchor=None, extra=""):
    anc = f' text-anchor="{anchor}"' if anchor else ""
    return (f'<text x="{x:.2f}" y="{y:.2f}" {font_attrs(key, size, fill)}{anc}'
            f' xml:space="preserve"{extra}>{escape(s)}</text>')


# ---------------------------------------------------------------- colors ---
def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    """Mix colour a toward b by t (0..1)."""
    A, B = _hex(a), _hex(b)
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(A, B))


INK = "#231f1c"
INK2 = "#4a433d"
MUTED = "#7b726a"
PAPER = "#f7f3ee"
WHITE = "#ffffff"
RULE = "#e4dbd2"
VERSION_C = "#0e7490"

GROUPS = {
    "overview": ("#b7410e", "Overview"),
    "lang": ("#c2410c", "Core language"),
    "core": ("#0f766e", "Crate: core"),
    "alloc": ("#6d28d9", "Crate: alloc"),
    "std": ("#1d4ed8", "Crate: std"),
    "pm": ("#15803d", "Crates: proc_macro · test"),
    "ref": ("#9f1239", "Quick reference"),
}


class Theme:
    def __init__(self, accent):
        self.accent = accent
        self.dark = mix(accent, "#000000", 0.35)
        self.tint = mix(accent, WHITE, 0.90)
        self.tint2 = mix(accent, WHITE, 0.95)
        self.border = mix(accent, WHITE, 0.55)
        self.code_inline = mix(accent, "#000000", 0.30)


# --------------------------------------------------------- inline markup ---
_TOK = re.compile(r"(`[^`]+`)|(\*\*.+?\*\*)|(\*[^*\s][^*]*?\*)|(\{\d+\.\d+\})")


def parse_inline(s):
    """-> list of (text, style) with style in n,c,b,i,v"""
    out = []
    pos = 0
    for m in _TOK.finditer(s):
        if m.start() > pos:
            out.append((s[pos:m.start()], "n"))
        t = m.group(0)
        if m.group(1):
            out.append((t[1:-1], "c"))
        elif m.group(2):
            for tt, st in parse_inline(t[2:-2]):
                out.append((tt, {"n": "b", "i": "b"}.get(st, st)))
        elif m.group(3):
            out.append((t[1:-1], "i"))
        else:
            out.append((t[1:-1] + "+", "v"))
        pos = m.end()
    if pos < len(s):
        out.append((s[pos:], "n"))
    return out


class Ctx:
    """Sizing context: scale S and theme."""

    def __init__(self, S, theme, base=18.0):
        self.S = S
        self.th = theme
        self.base = base * S

    def style(self, st, bold_base=False, size=None, color=None):
        size = size or self.base
        color = color or INK
        if st == "n":
            return ("sans-b" if bold_base else "sans"), size, color
        if st == "b":
            return "sans-b", size, color
        if st == "i":
            return ("sans-i"), size, color
        if st == "c":
            cc = color if color == WHITE else self.th.code_inline
            return ("mono-b" if bold_base else "mono"), size * 0.9, cc
        if st == "v":
            vc = "#cffafe" if color == WHITE else VERSION_C
            return "sans-b", size * 0.68, vc
        raise ValueError(st)


_BREAK_AFTER = re.compile(r"(::|, |,|\(|<|/|_|\.|=|->|\|)")


def _split_long(seg_text, key, size, maxw):
    """Split a too-long unbreakable piece at code-ish boundaries."""
    parts = []
    cur = ""
    for piece in re.split(r"(?<=::)|(?<=,)|(?<=\()|(?<=<)|(?<=/)|(?<=_)|(?<=\.)|(?<=\|)", seg_text):
        if not piece:
            continue
        if cur and tw(cur + piece, key, size) > maxw:
            parts.append(cur)
            cur = piece
        else:
            cur += piece
    if cur:
        parts.append(cur)
    # hard split any part still too long
    final = []
    for p in parts:
        while tw(p, key, size) > maxw and len(p) > 1:
            n = len(p)
            while n > 1 and tw(p[:n], key, size) > maxw:
                n -= 1
            final.append(p[:n])
            p = p[n:]
        final.append(p)
    return final


def wrap_rich(ctx, text, maxw, bold_base=False, size=None, color=None):
    """Wrap rich text. Returns list of lines; each line = list of (text, fontkey, size, color)."""
    runs = parse_inline(text)
    # Build units: list of (segments, space_before, space_style)
    units = []
    cur = []
    pending_space = None
    first = True
    for txt, st in runs:
        for piece in re.findall(r"\s+|\S+", txt):
            if piece.isspace():
                if cur:
                    units.append((cur, pending_space))
                    cur = []
                pending_space = st
            else:
                if not cur and units == [] and first:
                    pending_space = None
                cur.append((piece, st))
                first = False
    if cur:
        units.append((cur, pending_space))

    def seg_fmt(piece, st):
        k, sz, col = ctx.style(st, bold_base, size, color)
        return (piece, k, sz, col)

    lines = []
    line = []
    lw = 0.0
    for segs, sp in units:
        fsegs = [seg_fmt(p, st) for p, st in segs]
        uw = sum(tw(p, k, sz) for p, k, sz, _ in fsegs)
        spw = 0.0
        sp_seg = None
        if sp is not None and line:
            sp_seg = seg_fmt(" ", sp)
            spw = tw(" ", sp_seg[1], sp_seg[2])
        if line and lw + spw + uw > maxw:
            lines.append(line)
            line, lw = [], 0.0
            sp_seg, spw = None, 0.0
        if not line and uw > maxw:
            # split the unit
            pieces = []
            for p, k, sz, col in fsegs:
                for sub in _split_long(p, k, sz, maxw):
                    pieces.append((sub, k, sz, col))
            for pc in pieces:
                w = tw(pc[0], pc[1], pc[2])
                if line and lw + w > maxw:
                    lines.append(line)
                    line, lw = [], 0.0
                line.append(pc)
                lw += w
            continue
        if sp_seg:
            line.append(sp_seg)
            lw += spw
        line.extend(fsegs)
        lw += uw
    if line:
        lines.append(line)
    return lines or [[]]


def line_width(line):
    return sum(tw(p, k, sz) for p, k, sz, _ in line)


def render_line(x, y, line, anchor=None):
    if not line:
        return ""
    # merge same-format neighbours
    merged = []
    for seg in line:
        if merged and merged[-1][1:] == seg[1:]:
            merged[-1] = (merged[-1][0] + seg[0],) + seg[1:]
        else:
            merged.append(seg)
    base = merged[0]
    anc = f' text-anchor="{anchor}"' if anchor else ""
    out = [f'<text x="{x:.2f}" y="{y:.2f}" {font_attrs(base[1], base[2], base[3])}{anc} xml:space="preserve">']
    for i, (t, k, sz, col) in enumerate(merged):
        if i == 0:
            out.append(escape(t))
        else:
            out.append(f'<tspan {font_attrs(k, sz, col)}>{escape(t)}</tspan>')
    out.append("</text>")
    return "".join(out)


def baseline(top, lh, size):
    return top + lh * 0.5 + size * 0.36


# ---------------------------------------------------------------- blocks ---
class Block:
    gap_before = 1.0  # multiples of base*0.6

    def layout(self, ctx, w):
        """Return (height, svg_string) with origin at (0,0)."""
        raise NotImplementedError


class P(Block):
    def __init__(self, text, size=1.0, color=None, bold=False, align=None):
        self.text, self.size, self.color, self.bold, self.align = text, size, color, bold, align

    def layout(self, ctx, w):
        size = ctx.base * self.size
        lh = size * 1.34
        lines = wrap_rich(ctx, self.text, w, self.bold, size, self.color or INK)
        out = []
        for i, ln in enumerate(lines):
            if self.align == "center":
                out.append(render_line(w / 2, baseline(i * lh, lh, size), ln, "middle"))
            else:
                out.append(render_line(0, baseline(i * lh, lh, size), ln))
        return len(lines) * lh, "".join(out)


class H(Block):
    """Sub-heading inside a card."""

    def __init__(self, text, rule=True):
        self.text, self.rule = text, rule

    def layout(self, ctx, w):
        size = ctx.base * 1.1
        lh = size * 1.3
        lines = wrap_rich(ctx, self.text, w, True, size, ctx.th.dark)
        out = [render_line(0, baseline(i * lh, lh, size), ln) for i, ln in enumerate(lines)]
        h = len(lines) * lh
        if self.rule:
            out.append(f'<rect x="0" y="{h + 2 * ctx.S:.2f}" width="{w:.2f}" height="{1.6 * ctx.S:.2f}" fill="{ctx.th.border}"/>')
            h += 6 * ctx.S
        return h, "".join(out)


class UL(Block):
    """Bulleted list. Items starting with two spaces are nested one level."""

    def __init__(self, *items, bullet="•", size=1.0, cols=1):
        self.items = list(items)
        self.bullet = bullet
        self.size = size
        self.cols = cols

    def _layout_items(self, ctx, w, items):
        size = ctx.base * self.size
        lh = size * 1.32
        out = []
        y = 0.0
        for it in items:
            lvl = 0
            while it.startswith("  "):
                lvl += 1
                it = it[2:]
            ind = lvl * size * 1.2
            bw = size * 1.0
            lines = wrap_rich(ctx, it, w - ind - bw, False, size)
            b = self.bullet if lvl == 0 else "–"
            out.append(text_el(ind, baseline(y, lh, size), b, "sans-b", size, ctx.th.accent))
            for i, ln in enumerate(lines):
                out.append(render_line(ind + bw, baseline(y + i * lh, lh, size), ln))
            y += len(lines) * lh + size * 0.18
        return y - size * 0.18, "".join(out)

    def layout(self, ctx, w):
        if self.cols == 1:
            return self._layout_items(ctx, w, self.items)
        gap = 16 * ctx.S
        cw = (w - gap * (self.cols - 1)) / self.cols
        n = len(self.items)
        per = -(-n // self.cols)
        out, hmax = [], 0
        for c in range(self.cols):
            h, s = self._layout_items(ctx, cw, self.items[c * per:(c + 1) * per])
            out.append(f'<g transform="translate({c * (cw + gap):.2f},0)">{s}</g>')
            hmax = max(hmax, h)
        return hmax, "".join(out)


# --- code -------------------------------------------------------------------
CODE_COLORS = [
    (Token.Comment, "#8a8178", "mono-i"),
    (Token.Keyword.Type, "#0f6e8c", "mono"),
    (Token.Keyword, "#b0361a", "mono-b"),
    (Token.Name.Function.Magic, "#8e3ba3", "mono-b"),
    (Token.Name.Builtin, "#0f6e8c", "mono"),
    (Token.Name.Class, "#0f6e8c", "mono"),
    (Token.Name.Function, "#4a3aa8", "mono"),
    (Token.Name.Attribute, "#6b7a2f", "mono"),
    (Token.Name.Label, "#a15c00", "mono"),
    (Token.Name.Decorator, "#6b7a2f", "mono"),
    (Token.Literal.String, "#2e7d32", "mono"),
    (Token.Literal.Number, "#b35c00", "mono"),
    (Token.Literal, "#b35c00", "mono"),
    (Token.Comment.Preproc, "#6b7a2f", "mono"),
    (Token.Operator, "#4a4440", "mono"),
    (Token.Punctuation, "#4a4440", "mono"),
    (Token.Generic.Prompt, "#8a8178", "mono-b"),
]
_LEXERS = {"rust": RustLexer, "toml": TOMLLexer, "sh": BashLexer, "text": TextLexer}


def _tok_style(tt):
    for base, col, key in CODE_COLORS:
        if tt in base:
            return col, key
    return INK, "mono"


def highlight(code, lang):
    lexer = _LEXERS[lang](stripnl=False, ensurenl=False)
    lines = [[]]
    for tt, val in lexer.get_tokens(code):
        col, key = _tok_style(tt)
        parts = val.split("\n")
        for i, p in enumerate(parts):
            if i > 0:
                lines.append([])
            if p:
                lines[-1].append((p, key, col))
    while lines and not lines[-1]:
        lines.pop()
    return lines


class CODE(Block):
    def __init__(self, code, lang="rust", size=0.84, caption=None):
        self.code = code.strip("\n")
        # dedent
        ls = self.code.split("\n")
        ind = min((len(l) - len(l.lstrip()) for l in ls if l.strip()), default=0)
        self.code = "\n".join(l[ind:] for l in ls)
        self.lang, self.size, self.caption = lang, size, caption

    def layout(self, ctx, w):
        size = ctx.base * self.size
        pad = 12 * ctx.S
        lines = highlight(self.code, self.lang)
        longest = max((sum(len(t) for t, _, _ in ln) for ln in lines), default=1)
        cw = metrics("mono").width("M", 1.0) * 1.015
        need = longest * cw * size
        if need > w - 2 * pad:
            size = (w - 2 * pad) / (longest * cw)
        self.ratio = size / ctx.base
        lh = size * 1.3
        h = len(lines) * lh + 2 * pad
        out = [f'<rect x="0" y="0" width="{w:.2f}" height="{h:.2f}" rx="{8 * ctx.S:.2f}" fill="#f6f1ea" stroke="{RULE}" stroke-width="{1.2 * ctx.S:.2f}"/>',
               f'<rect x="0" y="0" width="{4 * ctx.S:.2f}" height="{h:.2f}" fill="{ctx.th.border}"/>']
        for i, ln in enumerate(lines):
            if not ln:
                continue
            y = baseline(pad + i * lh, lh, size)
            segs = [(t, k, size, col) for t, k, col in ln]
            # leading spaces -> x offset (robust across renderers)
            first = segs[0][0]
            lead = len(first) - len(first.lstrip(" "))
            x0 = pad + lead * cw * size
            segs[0] = (first[lead:],) + segs[0][1:]
            if not segs[0][0]:
                segs = segs[1:]
                if not segs:
                    continue
            out.append(render_line(x0, y, segs))
        cap_h = 0
        if self.caption:
            csize = ctx.base * 0.8
            clines = wrap_rich(ctx, self.caption, w, False, csize, MUTED)
            clh = csize * 1.3
            for i, ln in enumerate(clines):
                out.append(render_line(0, h + 4 * ctx.S + baseline(i * clh, clh, csize), ln))
            cap_h = 4 * ctx.S + len(clines) * clh
        return h + cap_h, "".join(out)


# --- tables -----------------------------------------------------------------
class TABLE(Block):
    """header: list of str or None; rows: list of lists of rich text."""

    def __init__(self, rows, header=None, widths=None, size=0.92, code_cols=(), zebra=True, bold_first=False):
        self.rows, self.header = rows, header
        n = len(header) if header else len(rows[0])
        self.widths = widths or [1.0 / n] * n
        tot = sum(self.widths)
        self.widths = [x / tot for x in self.widths]
        self.size = size
        self.code_cols = set(code_cols)
        self.zebra = zebra
        self.bold_first = bold_first

    def _cell(self, ctx, txt, ci):
        if ci in self.code_cols and txt and "`" not in txt and not txt.startswith("!"):
            m = re.match(r"^(.*?)\s*(\{\d+\.\d+\})$", txt)
            txt = f"`{m.group(1)}` {m.group(2)}" if m else "`" + txt + "`"
        if txt.startswith("!"):
            txt = txt[1:]
        return txt

    def layout(self, ctx, w):
        size = ctx.base * self.size
        lh = size * 1.28
        px, py = 7 * ctx.S, 5 * ctx.S
        cws = [w * f for f in self.widths]
        xs = [sum(cws[:i]) for i in range(len(cws))]
        out = []
        y = 0.0

        def row(cells, header=False, idx=0):
            nonlocal y
            wrapped = []
            for ci, c in enumerate(cells):
                txt = c if header else self._cell(ctx, c, ci)
                bold = header or (self.bold_first and ci == 0)
                col = WHITE if header else INK
                wrapped.append(wrap_rich(ctx, txt, cws[ci] - 2 * px, bold, size, col) if txt else [[]])
            rh = max(len(l) for l in wrapped) * lh + 2 * py
            if header:
                out.append(f'<rect x="0" y="{y:.2f}" width="{w:.2f}" height="{rh:.2f}" fill="{ctx.th.dark}"/>')
            elif self.zebra and idx % 2 == 1:
                out.append(f'<rect x="0" y="{y:.2f}" width="{w:.2f}" height="{rh:.2f}" fill="{ctx.th.tint2}"/>')
            for ci, lines in enumerate(wrapped):
                for li, ln in enumerate(lines):
                    out.append(render_line(xs[ci] + px, baseline(y + py + li * lh, lh, size), ln))
            y += rh
            if not header:
                out.append(f'<rect x="0" y="{y - 0.8 * ctx.S:.2f}" width="{w:.2f}" height="{0.8 * ctx.S:.2f}" fill="{RULE}"/>')

        if self.header:
            row(self.header, header=True)
        for i, r in enumerate(self.rows):
            row(r, idx=i)
        return y, "".join(out)


class KV(TABLE):
    """Two-column term/description list. Terms default to code style;
    prefix a term with '!' to render it as plain text."""

    def __init__(self, rows, tw=0.38, size=0.92, code=True, header=None):
        super().__init__([list(r) for r in rows], header=header, widths=[tw, 1 - tw], size=size,
                         code_cols=(0,) if code else (), zebra=True)


class NOTE(Block):
    def __init__(self, text, label="Note", kind="info"):
        self.text, self.label, self.kind = text, label, kind

    def layout(self, ctx, w):
        size = ctx.base * 0.95
        lh = size * 1.32
        pad = 11 * ctx.S
        bar = 6 * ctx.S
        col = {"info": ctx.th.accent, "warn": "#b45309", "tip": "#15803d", "unsafe": "#b91c1c"}[self.kind]
        bg = mix(col, WHITE, 0.9)
        txt = f"**{self.label}:** {self.text}" if self.label else self.text
        lines = wrap_rich(ctx, txt, w - 2 * pad - bar, False, size)
        h = len(lines) * lh + 2 * pad
        out = [f'<rect x="0" y="0" width="{w:.2f}" height="{h:.2f}" rx="{6 * ctx.S:.2f}" fill="{bg}"/>',
               f'<rect x="0" y="0" width="{bar:.2f}" height="{h:.2f}" fill="{col}"/>']
        for i, ln in enumerate(lines):
            out.append(render_line(bar + pad, baseline(pad + i * lh, lh, size), ln))
        return h, "".join(out)


class SPACER(Block):
    def __init__(self, h=10):
        self.h = h

    def layout(self, ctx, w):
        return self.h * ctx.S, ""


class DIAGRAM(Block):
    """Box-and-arrow diagram.

    height: in base-units (multiplied by scale)
    nodes: dict id -> dict(x, y, w, h in 0..1 fractions of block size,
                           label=str with '\\n' for lines (first line bold),
                           style in {'accent','tint','outline','dark','muted','code'},
                           mono=bool)
    edges: list of (from, to, label|None, opts dict)
      opts: dashed, color, both (double arrow)
            start, end: (fx, fy) attachment point as a fraction of the node's box
                        (default: where the centre-to-centre line leaves the box)
            via:        [(x, y), …] way-points in block fractions, for routing round boxes
            at:         (x, y) label centre in block fractions
            side:       1 / -1 puts the label beside the line (1 = above or right), 0 = on it
                        (default: on the line if enough of the arrow stays visible)

    Edge labels are drawn after the boxes, so no box can cover them. Node text
    that is too large for its box is shrunk to fit, with a build warning.
    """

    def __init__(self, height, nodes, edges=(), labels=(), size=0.9):
        self.height, self.nodes, self.edges, self.labels, self.size = height, nodes, list(edges), list(labels), size

    def layout(self, ctx, w):
        S = ctx.S
        H = self.height * S
        size = ctx.base * self.size
        th = ctx.th
        out = []
        aid = f"arr{id(self) % 100000}"
        out.append(f'<defs><marker id="{aid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="{7}" markerHeight="{7}" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK2}"/></marker></defs>')
        boxes = {}
        self.shrunk = {}  # node id -> factor, for the build warning
        for nid, n in self.nodes.items():
            x, y, bw, bh = n["x"] * w, n["y"] * H, n["w"] * w, n["h"] * H
            boxes[nid] = (x, y, bw, bh)
        # lines first (under the boxes); their labels are collected and drawn last
        edge_labels = []
        for e in self.edges:
            a, b = e[0], e[1]
            lab = e[2] if len(e) > 2 else None
            opts = e[3] if len(e) > 3 else {}
            via = [(vx * w, vy * H) for vx, vy in opts.get("via", ())]
            p1, p2 = (_port(boxes[k], opts.get(o)) for k, o in ((a, "start"), (b, "end")))
            n1, n2 = (via[0], via[-1]) if via else (p2, p1)
            q1 = _toward(p1, n1, 4 * S) if "start" in opts else _clip(p1, n1, boxes[a], 4 * S)
            q2 = _toward(p2, n2, 6 * S) if "end" in opts else _clip(p2, n2, boxes[b], 6 * S)
            col = opts.get("color", INK2)
            dash = f' stroke-dasharray="{10 * S:.1f},{7 * S:.1f}"' if opts.get("dashed") else ""
            start = f' marker-start="url(#{aid})"' if opts.get("both") else ""
            attrs = f'stroke="{col}" stroke-width="{2.4 * S:.2f}"{dash} marker-end="url(#{aid})"{start}/>'
            if via:
                pts = " ".join(f"{px:.2f},{py:.2f}" for px, py in (q1, *via, q2))
                out.append(f'<polyline points="{pts}" fill="none" {attrs}')
            else:
                out.append(f'<line x1="{q1[0]:.2f}" y1="{q1[1]:.2f}" x2="{q2[0]:.2f}" y2="{q2[1]:.2f}" {attrs}')
            if lab:
                ls = size * 0.82
                lines = lab.split("\n")
                lw = max(tw(l, "sans-sb", ls) for l in lines) + 10 * S
                lhh = ls * 1.25
                lh_ = lhh * len(lines)
                if "at" in opts:
                    mx, my = opts["at"][0] * w, opts["at"][1] * H
                else:
                    mx, my = (q1[0] + q2[0]) / 2, (q1[1] + q2[1]) / 2
                    dx, dy = q2[0] - q1[0], q2[1] - q1[1]
                    dist = math.hypot(dx, dy) or 1
                    ux, uy = abs(dx) / dist, abs(dy) / dist
                    covered = min(lw / ux if ux else dist, lh_ / uy if uy else dist)
                    side = opts.get("side", 0 if dist - covered > 70 * S else 1)
                    if side:
                        # unit normal, pointing up (or right, for vertical lines)
                        nx, ny = dy / dist, -dx / dist
                        if ny > 1e-6 or (abs(ny) <= 1e-6 and nx < 0):
                            nx, ny = -nx, -ny
                        off = (abs(nx) * lw + abs(ny) * lh_) / 2 + 11 * S
                        mx, my = mx + side * nx * off, my + side * ny * off
                edge_labels.append(f'<rect x="{mx - lw / 2:.2f}" y="{my - lh_ / 2:.2f}" width="{lw:.2f}" height="{lh_:.2f}" rx="{4 * S:.1f}" fill="{PAPER}" stroke="{RULE}" stroke-width="{S:.2f}"/>')
                for i, l in enumerate(lines):
                    edge_labels.append(text_el(mx, baseline(my - lh_ / 2 + i * lhh, lhh, ls), l, "sans-sb", ls, INK2, "middle"))
        for nid, n in self.nodes.items():
            x, y, bw, bh = boxes[nid]
            style = n.get("style", "tint")
            fill, stroke, tc = {
                "accent": (th.accent, th.accent, WHITE),
                "dark": (th.dark, th.dark, WHITE),
                "tint": (th.tint, th.border, INK),
                "outline": (WHITE, th.border, INK),
                "muted": ("#efe9e2", RULE, INK2),
                "code": ("#f6f1ea", RULE, INK),
                "none": ("none", "none", INK),
            }[style]
            if style != "none":
                dash = f' stroke-dasharray="{8 * S:.1f},{6 * S:.1f}"' if n.get("dashed") else ""
                out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{bw:.2f}" height="{bh:.2f}" rx="{n.get("r", 8) * S:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{2 * S:.2f}"{dash}/>')
            lines = n.get("label", "").split("\n")
            fs = size * n.get("fs", 1.0)
            fam = "mono" if n.get("mono") else "sans"
            need_w = max(tw(l, fam if i else fam + "-b", fs * 0.88 if i else fs) for i, l in enumerate(lines))
            fit = min(1.0, (bw - 16 * S) / max(need_w, 1), (bh - 8 * S) / (fs * 1.25 * len(lines)))
            if fit < 1:
                self.shrunk[nid] = fit
                fs *= fit
            lhh = fs * 1.25
            ty = y + bh / 2 - lhh * len(lines) / 2
            align = n.get("align", "middle")
            for i, l in enumerate(lines):
                mono = n.get("mono", False)
                if i == 0:
                    key = "mono-b" if mono else "sans-b"
                else:
                    key = "mono" if mono else "sans"
                s_ = fs if i == 0 else fs * 0.88
                if align == "start":
                    out.append(text_el(x + 10 * S, baseline(ty + i * lhh, lhh, s_), l, key, s_, tc))
                else:
                    out.append(text_el(x + bw / 2, baseline(ty + i * lhh, lhh, s_), l, key, s_, tc, "middle"))
        out.extend(edge_labels)
        for lb in self.labels:
            # free labels: (x, y, text, opts)
            x, y, t = lb[0] * w, lb[1] * H, lb[2]
            o = lb[3] if len(lb) > 3 else {}
            fs = size * o.get("fs", 0.85)
            key = o.get("font", "sans-sb")
            out.append(text_el(x, y, t, key, fs, o.get("color", MUTED), o.get("anchor")))
        return H, "".join(out)


def _port(box, frac):
    """Point at fraction (fx, fy) of a box; its centre if frac is None."""
    fx, fy = frac or (0.5, 0.5)
    return box[0] + fx * box[2], box[1] + fy * box[3]


def _toward(p, q, dist):
    """Point `dist` away from p in the direction of q."""
    d = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
    return p[0] + (q[0] - p[0]) * dist / d, p[1] + (q[1] - p[1]) * dist / d


def _clip(p, q, box, pad):
    """Point where segment p->q leaves box (expanded by pad)."""
    x, y, w, h = box
    x -= pad; y -= pad; w += 2 * pad; h += 2 * pad
    dx, dy = q[0] - p[0], q[1] - p[1]
    ts = []
    if dx:
        for bx in (x, x + w):
            t = (bx - p[0]) / dx
            yy = p[1] + t * dy
            if t > 0 and y - 0.01 <= yy <= y + h + 0.01:
                ts.append(t)
    if dy:
        for by in (y, y + h):
            t = (by - p[1]) / dy
            xx = p[0] + t * dx
            if t > 0 and x - 0.01 <= xx <= x + w + 0.01:
                ts.append(t)
    t = min(ts) if ts else 0
    return (p[0] + t * dx, p[1] + t * dy)


# ----------------------------------------------------------------- cards ---
class Tag:
    """Card(title, Tag("mem"), blocks…): pill label on the card header."""

    def __init__(self, text):
        self.text = text


class Card:
    def __init__(self, title, *blocks, span=1, tag=None):
        tags = [b for b in blocks if isinstance(b, Tag)]
        if tags:
            tag = tags[0].text
        self.title, self.span, self.tag = title, span, tag
        self.blocks = tuple(b for b in blocks if not isinstance(b, Tag))

    def layout(self, ctx, w):
        S = ctx.S
        th = ctx.th
        hs = ctx.base * 1.28
        pad = 18 * S
        # header
        tag_w = 0
        if self.tag:
            tsize = ctx.base * 0.8
            tag_w = tw(self.tag, "mono", tsize) + 24 * S
        tlines = wrap_rich(ctx, self.title, w - 2 * pad - tag_w, True, hs, WHITE)
        thh = len(tlines) * hs * 1.22 + 18 * S
        body = []
        y = thh + pad * 0.9
        for i, b in enumerate(self.blocks):
            if i > 0:
                y += ctx.base * 0.62 * b.gap_before
            h, s = b.layout(ctx, w - 2 * pad)
            body.append(f'<g transform="translate({pad:.2f},{y:.2f})">{s}</g>')
            y += h
        y += pad
        self._h = y
        self._parts = (tlines, thh, body, tag_w)
        return y

    def render(self, ctx, w, h):
        S = ctx.S
        th = ctx.th
        tlines, thh, body, tag_w = self._parts
        hs = ctx.base * 1.28
        pad = 18 * S
        r = 10 * S
        out = [f'<rect x="0" y="0" width="{w:.2f}" height="{h:.2f}" rx="{r:.2f}" fill="{WHITE}" stroke="{th.border}" stroke-width="{2 * S:.2f}"/>',
               f'<path d="M0,{thh:.2f} L0,{r:.2f} Q0,0 {r:.2f},0 L{w - r:.2f},0 Q{w:.2f},0 {w:.2f},{r:.2f} L{w:.2f},{thh:.2f} Z" fill="{th.accent}"/>']
        lh = hs * 1.22
        for i, ln in enumerate(tlines):
            out.append(render_line(pad, baseline(9 * S + i * lh, lh, hs), ln))
        if self.tag:
            tsize = ctx.base * 0.8
            tws = tw(self.tag, "mono", tsize) + 16 * S
            tx = w - pad - tws
            th_ = tsize * 1.6
            ty = (thh - th_) / 2
            out.append(f'<rect x="{tx:.2f}" y="{ty:.2f}" width="{tws:.2f}" height="{th_:.2f}" rx="{th_ / 2:.2f}" fill="{th.dark}"/>')
            out.append(text_el(tx + tws / 2, ty + th_ * 0.5 + tsize * 0.36, self.tag, "mono", tsize, WHITE, "middle"))
        out.extend(body)
        return "".join(out)


# ---------------------------------------------------------------- poster ---
W_IN, H_IN = 72, 48
PT = 72
PW, PH = W_IN * PT, H_IN * PT
MARGIN = 72
HEADER_H = 470
FOOTER_H = 152
COLS = 5
GUTTER = 34


class Poster:
    def __init__(self, number, title, subtitle, group, cards, short="", slug="", crates="", cols=COLS,
                 base=18.0, smin=0.72, smax=1.55):
        self.number, self.title, self.subtitle, self.group = number, title, subtitle, group
        self.short = short or title
        self.slug = slug or re.sub(r"[^a-z0-9]+", "-", self.short.lower()).strip("-")
        self.cards, self.crates, self.cols, self.base = cards, crates, cols, base
        self.smin, self.smax = smin, smax


def _place(cards, ctx, cols, colw, gutter, strategy="order"):
    """Masonry placement.
    order: cards in given order, each into the currently shortest column(s).
    lpt:   spanning cards first (top), then single cards largest-first into the
           shortest column; each column is then re-stacked in source order."""
    gap = 26 * ctx.S
    sized = []
    for i, c in enumerate(cards):
        span = min(c.span, cols)
        w = colw * span + gutter * (span - 1)
        sized.append((i, c, span, w, c.layout(ctx, w)))
    heights = [0.0] * cols
    placed = []

    def put(i, c, span, w, h):
        best, besty = 0, None
        for s_ in range(cols - span + 1):
            y = max(heights[s_:s_ + span])
            if besty is None or y < besty - 0.5:
                best, besty = s_, y
        y0 = besty + (gap if besty > 0 else 0)
        placed.append([c, best, span, y0, h, w, i])
        for s_ in range(best, best + span):
            heights[s_] = y0 + h

    if strategy == "order":
        for it in sized:
            put(*it)
    else:
        for it in sized:
            if it[2] > 1:
                put(*it)
        singles = sorted([it for it in sized if it[2] == 1], key=lambda t: -t[4])
        for it in singles:
            put(*it)
        # re-stack singles per column in source order
        for col in range(cols):
            items = sorted([p_ for p_ in placed if p_[2] == 1 and p_[1] == col], key=lambda p_: p_[6])
            base = max([p_[3] + p_[4] for p_ in placed if p_[2] > 1 and p_[1] <= col < p_[1] + p_[2]] or [None]) \
                if any(p_[2] > 1 and p_[1] <= col < p_[1] + p_[2] for p_ in placed) else None
            y = 0.0 if base is None else base + gap
            for p_ in items:
                p_[3] = y
                y += p_[4] + gap
            heights[col] = y - gap if items else (base or 0.0)
    return placed, max(heights), gap


def layout_poster(p: Poster, series):
    accent, glabel = GROUPS[p.group]
    th = Theme(accent)
    top = MARGIN + HEADER_H - 20
    bottom = PH - MARGIN - FOOTER_H - 10
    avail = bottom - top
    colw = (PW - 2 * MARGIN - GUTTER * (p.cols - 1)) / p.cols

    results = []
    for strat in ("order", "lpt"):
        lo, hi = p.smin, p.smax
        best = None
        for _ in range(16):
            mid = (lo + hi) / 2
            ctx = Ctx(mid, th, p.base)
            placed, hmax, gap = _place(p.cards, ctx, p.cols, colw, GUTTER, strat)
            if hmax <= avail:
                best = mid
                lo = mid
            else:
                hi = mid
        results.append((best or 0, strat))
    (s_order, _), (s_lpt, _) = results
    best, strat = (s_order, "order") if s_order >= 0.97 * s_lpt else (s_lpt, "lpt")
    if not best:
        best = p.smin
        print(f"   ! poster {p.number} overflows even at minimum scale")
    ctx = Ctx(best, th, p.base)
    placed, hmax, gap = _place(p.cards, ctx, p.cols, colw, GUTTER, strat)
    for c in p.cards:
        for b in c.blocks:
            if isinstance(b, CODE) and b.ratio < 0.66:
                print(f"   ! small code ({b.ratio:.2f}) in card {c.title!r}: {b.code.splitlines()[0][:50]!r}")
            if isinstance(b, DIAGRAM):
                for nid, fit in b.shrunk.items():
                    print(f"   ! diagram text shrunk to {fit:.2f} to fit box {nid!r} in card {c.title!r}")
    _justify(placed, p.cols, avail, gap)
    # stretch the bottom card of every column to the bottom edge
    for item in placed:
        c, col, span, y0, h, w, _ = item
        cols_ = range(col, col + span)
        is_bottom = True
        for other in placed:
            if other is item:
                continue
            oc, ocol, ospan, oy0, oh, ow, _ = other
            if set(range(ocol, ocol + ospan)) & set(cols_) and oy0 > y0:
                is_bottom = False
                break
        if is_bottom:
            item[4] = avail - y0
    return th, ctx, placed, top, colw, best


def _justify(placed, cols, avail, gap):
    """Spread leftover height in span-free columns across the gaps."""
    for col in range(cols):
        items = sorted([p for p in placed if p[1] <= col < p[1] + p[2]], key=lambda p: p[3])
        if not items or any(p[2] > 1 for p in items) or len(items) < 2:
            continue
        bottom = items[-1][3] + items[-1][4]
        left = avail - bottom
        if left <= 0:
            continue
        extra = min(left / (len(items) - 1), gap * 2.5)
        for k, p in enumerate(items):
            p[3] += extra * k


def render_poster(p: Poster, series, meta):
    th, ctx, placed, top, colw, S = layout_poster(p, series)
    accent = th.accent
    out = []
    out.append(f'<?xml version="1.0" encoding="UTF-8"?>\n'
               f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="{W_IN}in" height="{H_IN}in" viewBox="0 0 {PW} {PH}">\n'
               f'<title>{escape(f"Sheet {p.number:02d}: {p.title}")}</title>\n'
               f'<desc>{escape(meta["series"])} — {escape(p.subtitle)}. {escape(meta["version_line"])}</desc>\n')
    lic = meta["license"]
    out.append(f'<metadata><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" '
               f'xmlns:cc="http://creativecommons.org/ns#" xmlns:dc="http://purl.org/dc/elements/1.1/">'
               f'<cc:Work rdf:about=""><dc:title>{escape(p.title)}</dc:title>'
               f'<dc:rights>{escape(lic["text"])}</dc:rights>'
               f'<cc:license rdf:resource="{lic["url"]}"/></cc:Work>'
               f'<cc:License rdf:about="{lic["url"]}"/></rdf:RDF></metadata>\n')
    out.append(f'<rect x="0" y="0" width="{PW}" height="{PH}" fill="{PAPER}"/>')
    # header band
    band_h = MARGIN + HEADER_H - 90
    out.append(f'<g id="header"><rect x="0" y="0" width="{PW}" height="{band_h}" fill="#1c1917"/>')
    out.append(f'<rect x="0" y="{band_h}" width="{PW}" height="16" fill="{accent}"/>')
    gl = GROUPS[p.group][1]
    out.append(text_el(MARGIN, MARGIN + 34, f"{meta['series'].upper()}   ·   {gl.upper()}", "sans-b", 32, mix(accent, WHITE, 0.45)))
    title_size = 132
    tsz = title_size
    maxw = PW - 2 * MARGIN - 900
    while tw(p.title, "disp", tsz) > maxw:
        tsz -= 2
    out.append(text_el(MARGIN - 4, MARGIN + 60 + tsz * 0.92, p.title, "disp", tsz, WHITE))
    out.append(text_el(MARGIN, MARGIN + 60 + tsz * 0.92 + 72, p.subtitle, "sans", 40, "#d6d0ca"))
    # sheet number
    num = f"{p.number:02d}"
    out.append(text_el(PW - MARGIN, MARGIN + 238, num, "disp", 300, accent, "end"))
    out.append(text_el(PW - MARGIN - tw(num, "disp", 300) - 30, MARGIN + 120, "SHEET", "sans-b", 34, "#a8a29e", "end"))
    out.append(text_el(PW - MARGIN - tw(num, "disp", 300) - 30, MARGIN + 166, f"OF {len(series):02d}", "sans-b", 34, "#a8a29e", "end"))
    if p.crates:
        out.append(text_el(PW - MARGIN - tw(num, "disp", 300) - 30, MARGIN + 236, p.crates, "mono", 36, mix(accent, WHITE, 0.55), "end"))
    out.append("</g>")
    # cards
    out.append('<g id="cards">')
    for c, col, span, y0, h, w, _ in placed:
        x = MARGIN + col * (colw + GUTTER)
        out.append(f'<g transform="translate({x:.2f},{top + y0:.2f})">{c.render(ctx, w, h)}</g>')
    out.append("</g>")
    # footer
    fy = PH - MARGIN - FOOTER_H + 20
    out.append('<g id="footer">')
    out.append(f'<rect x="{MARGIN}" y="{fy - 12}" width="{PW - 2 * MARGIN}" height="2" fill="{RULE}"/>')
    n = len(series)
    tabs_w = PW - 2 * MARGIN
    tab_gap = 8
    tw_ = (tabs_w - tab_gap * (n - 1)) / n
    for i, (num_i, short, grp) in enumerate(series):
        tx = MARGIN + i * (tw_ + tab_gap)
        cur = num_i == p.number
        gacc = GROUPS[grp][0]
        fill = gacc if cur else mix(gacc, WHITE, 0.86)
        tc = WHITE if cur else mix(gacc, "#000000", 0.3)
        out.append(f'<rect x="{tx:.2f}" y="{fy + 4}" width="{tw_:.2f}" height="44" rx="8" fill="{fill}"/>')
        lab = f"{num_i:02d}  {short}"
        fs = 19
        while tw(lab, "sans-sb", fs) > tw_ - 16 and fs > 10:
            fs -= 0.5
        out.append(text_el(tx + tw_ / 2, fy + 4 + 22 + fs * 0.36, lab, "sans-b" if cur else "sans-sb", fs, tc, "middle"))
    out.append(text_el(MARGIN, fy + 88, meta["footer_left"], "sans", 21, MUTED))
    out.append(text_el(PW - MARGIN, fy + 88, meta["footer_right"], "sans", 21, MUTED, "end"))
    # CC0 public-domain notice
    lic = meta["license"]
    py = fy + 104
    pill = lic["badge"]
    pw_ = tw(pill, "sans-b", 20) + 28
    out.append(f'<g id="license"><rect x="{MARGIN}" y="{py}" width="{pw_:.2f}" height="30" rx="15" fill="{INK}"/>')
    out.append(text_el(MARGIN + pw_ / 2, py + 15 + 20 * 0.36, pill, "sans-b", 20, WHITE, "middle"))
    out.append(text_el(MARGIN + pw_ + 16, py + 15 + 21 * 0.36, lic["text"], "sans-sb", 21, INK2))
    out.append("</g>")
    out.append("</g>")
    out.append("</svg>\n")
    return "".join(out), S
