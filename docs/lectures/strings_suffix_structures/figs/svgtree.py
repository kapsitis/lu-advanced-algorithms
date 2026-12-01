"""Tries, suffix tries and suffix trees drawn as SVG (standard library only).

Shared module for the command-line scripts in this directory:

* ``trie.py``           -- trie of a set of words (predecessor search),
* ``suffix_trie.py``    -- suffix trie of one text (search paths, suffix links),
* ``suffix_trie_build.py`` -- online construction of a suffix trie, step by step,
* ``suffix_tree.py``    -- (generalized) suffix tree, optionally with SA and LCP.

Figures contain no natural-language text (only symbols of the strings, numbers
and the abbreviations SA, LCP), so they serve both the Latvian and the English
version of the lecture.

Symbols ("tokens"): an ordinary character, or a terminator ``$``, ``$1``, ``$2``...
Terminators sort before all letters and are drawn as ``$`` with a subscript.
"""

import math
import re
from xml.sax.saxutils import escape

FONT = "DejaVu Sans Mono, Menlo, Consolas, monospace"
CHAR_W = 0.62  # approximate glyph width of a monospace font, in em

# Colors (colorblind-friendly; also readable on white when printed in grayscale)
INK = "#222222"
LINK = "#d62728"       # suffix links
PATH = "#1f6fd1"       # highlighted search path
NEW = "#7cc3f2"        # nodes created in the last construction step
CURRENT = "#f2a33a"    # node where the construction step stops
FOUND = "#2ca02c"      # leaves found below a node
FAINT = "#9a9a9a"


# ---------------------------------------------------------------- tokens ----

def tokenize(text):
    """'ab$1c$2' -> ['a', 'b', '$1', 'c', '$2'];  'ab$' -> ['a', 'b', '$']."""
    return re.findall(r"\$\d*|.", text)


def sym_key(tok):
    if tok.startswith("$"):
        return (0, int(tok[1:] or 0), "")
    return (1, 0, tok)


def is_term(tok):
    return tok.startswith("$")


# ----------------------------------------------------------------- trees ----

class Node:
    __slots__ = ("label", "children", "parent", "path", "terminal", "suffix",
                 "x", "y", "depth", "fill", "ring", "note")

    def __init__(self, label=(), parent=None):
        self.label = list(label)      # tokens on the edge from the parent
        self.children = {}            # first token -> Node
        self.parent = parent
        self.path = (parent.path if parent else []) + self.label
        self.terminal = False         # a word / suffix ends here
        self.suffix = None            # start position (leaves of suffix structures)
        self.x = self.y = 0.0
        self.depth = 0
        self.fill = None
        self.ring = None
        self.note = None              # small text below the node

    def sorted_children(self):
        return [self.children[k] for k in sorted(self.children, key=sym_key)]

    def is_leaf(self):
        return not self.children

    def nodes(self):
        yield self
        for c in self.sorted_children():
            yield from c.nodes()

    def leaves(self):
        return [v for v in self.nodes() if v.is_leaf()]


def build_trie(words):
    """Uncompressed trie; every word is a list of tokens."""
    root = Node()
    for w in words:
        v = root
        for t in w:
            if t not in v.children:
                v.children[t] = Node([t], v)
            v = v.children[t]
        v.terminal = True
    return root


def suffix_trie(tokens):
    """Suffix trie: all suffixes tokens[i:] (including the empty one at the root)."""
    root = build_trie([tokens[i:] for i in range(len(tokens))])
    for i in range(len(tokens)):
        find(root, tokens[i:]).suffix = i
    return root


def compress(root):
    """Merge chains of non-branching nodes (that are not word ends)."""
    for key, c in list(root.children.items()):
        while len(c.children) == 1 and not c.terminal:
            (g,) = c.children.values()
            g.label = c.label + g.label
            g.parent = root
            c = g
        root.children[key] = c
        compress(c)
    return root


def suffix_tree(tokens):
    return compress(suffix_trie(tokens))


def find(root, tokens):
    """Node whose path is exactly `tokens` (None if it ends inside an edge or is missing)."""
    v, i = root, 0
    while i < len(tokens):
        c = v.children.get(tokens[i])
        if c is None or c.label != tokens[i:i + len(c.label)]:
            return None
        v, i = c, i + len(c.label)
    return v


def walk(root, tokens):
    """Follow `tokens` from the root. Returns (edges walked as (parent, child)
    pairs, the last node reached, number of tokens matched)."""
    v, i, edges = root, 0, []
    while i < len(tokens):
        c = v.children.get(tokens[i])
        if c is None:
            break
        k = 0
        while k < len(c.label) and i + k < len(tokens) and c.label[k] == tokens[i + k]:
            k += 1
        edges.append((v, c))
        i += k
        v = c
        if k < len(c.label):
            break
    return edges, v, i


def suffix_link_target(root, v):
    """Node for the path of v without its first token (None for root / missing)."""
    if v is root or not v.path:
        return None
    return find(root, v.path[1:])


# ---------------------------------------------------------------- layout ----

def layout(root, dx=34.0, dy=40.0, size=13, pad=18.0):
    """Tidy layout. Every subtree gets a horizontal slot that is at least `dx`
    wide per leaf and at least as wide as the label on the edge above it;
    children are placed side by side in sorted order (so leaves appear in
    lexicographic order), an inner node is centered above its first and last
    child, and y grows with the edge depth."""
    width = {}

    def measure(v):
        kids = v.sorted_children()
        w = sum(measure(c) for c in kids) if kids else dx
        w = max(w, text_width(v.label, size) + pad)
        width[id(v)] = w
        return w

    def place(v, x0, d):
        v.depth, v.y = d, d * dy
        kids = v.sorted_children()
        if not kids:
            v.x = x0 + width[id(v)] / 2
            return
        x = x0 + (width[id(v)] - sum(width[id(c)] for c in kids)) / 2
        for c in kids:
            place(c, x, d + 1)
            x += width[id(c)]
        v.x = (kids[0].x + kids[-1].x) / 2

    measure(root)
    place(root, 0.0, 0)
    return root


# ------------------------------------------------------------------- SVG ----

class Svg:
    """Collects SVG elements and keeps track of the bounding box."""

    def __init__(self):
        self.items = []
        self.box = [math.inf, math.inf, -math.inf, -math.inf]

    def grow(self, x0, y0, x1=None, y1=None):
        x1 = x0 if x1 is None else x1
        y1 = y0 if y1 is None else y1
        b = self.box
        b[0], b[1] = min(b[0], x0, x1), min(b[1], y0, y1)
        b[2], b[3] = max(b[2], x0, x1), max(b[3], y0, y1)

    def add(self, s, box=None):
        self.items.append(s)
        if box:
            self.grow(*box)

    def include(self, other, dx, dy):
        self.add(f'<g transform="translate({dx:.1f},{dy:.1f})">' + "".join(other.items) + "</g>")
        b = other.box
        self.grow(b[0] + dx, b[1] + dy, b[2] + dx, b[3] + dy)

    def render(self, margin=10):
        x0, y0, x1, y1 = self.box
        x0, y0, w, h = x0 - margin, y0 - margin, x1 - x0 + 2 * margin, y1 - y0 + 2 * margin
        defs = "".join(
            f'<marker id="arr-{name}" viewBox="0 0 10 10" refX="9" refY="5" '
            f'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>'
            for name, col in (("link", LINK), ("path", PATH), ("ink", INK)))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {y0:.1f} {w:.1f} {h:.1f}" '
                f'width="{w:.0f}" height="{h:.0f}" font-family="{FONT}">'
                f'<defs>{defs}</defs>'
                f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#ffffff"/>'
                + "".join(self.items) + "</svg>\n")


def token_text(tokens, size):
    """SVG <tspan> markup of a token list; terminators $k get a subscript k."""
    out, sub = [], size * 0.32
    for t in tokens:
        if is_term(t) and len(t) > 1:
            out.append(f'<tspan>$</tspan><tspan dy="{sub:.1f}" font-size="{size * 0.68:.1f}">'
                       f'{escape(t[1:])}</tspan><tspan dy="{-sub:.1f}"></tspan>')
        else:
            out.append(escape(t))
    return "".join(out)


def text_width(tokens, size):
    n = sum(1 if not (is_term(t) and len(t) > 1) else 1 + 0.68 * len(t[1:]) for t in tokens)
    return n * size * CHAR_W


def text(svg, x, y, tokens_or_str, size=13, anchor="middle", color=INK, weight="normal", rotate=None, halo=3):
    toks = tokenize(tokens_or_str) if isinstance(tokens_or_str, str) else tokens_or_str
    w = text_width(toks, size)
    tr = f' transform="rotate({rotate:.1f},{x:.1f},{y:.1f})"' if rotate else ""
    svg.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'dominant-baseline="central" fill="{color}" font-weight="{weight}"{tr} '
            f'stroke="#ffffff" stroke-width="{halo}" stroke-linejoin="round" paint-order="stroke">{token_text(toks, size)}</text>')
    if rotate:
        r = max(w, size) / 2 + 2
        svg.grow(x - r, y - r, x + r, y + r)
    else:
        left = {"start": x, "middle": x - w / 2, "end": x - w}[anchor]
        svg.grow(left - 2, y - size * 0.7, left + w + 2, y + size * 0.7)


def shorten(x0, y0, x1, y1, r0, r1):
    d = math.hypot(x1 - x0, y1 - y0) or 1.0
    ux, uy = (x1 - x0) / d, (y1 - y0) / d
    return x0 + ux * r0, y0 + uy * r0, x1 - ux * r1, y1 - uy * r1


def draw_edge(svg, p, c, color=INK, width=1.3, label=True, size=13, r=7.0, pos=None):
    """Edge p -> c; its label is centered on the edge (with a white halo)."""
    x0, y0, x1, y1 = shorten(p.x, p.y, c.x, c.y, r, r)
    svg.add(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>', (x0, y0, x1, y1))
    if label:
        if pos is None:  # label close to the child, where siblings are a full slot apart
            pos = max(0.5, 1 - (r + size * 0.9) / max(1.0, c.y - p.y))
        mx, my = p.x + (c.x - p.x) * pos, p.y + (c.y - p.y) * pos
        text(svg, mx, my, c.label, size, color=PATH if color == PATH else INK, halo=5)


def draw_node(svg, v, r=7.0, fill="#ffffff", stroke=INK, width=1.3, square=False, label=None, size=12):
    if square:
        h = max(r * 1.8, size * 1.35)
        w = max(h, text_width(tokenize(str(label)), size) + 8) if label is not None else h
        svg.add(f'<rect x="{v.x - w / 2:.1f}" y="{v.y - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" '
                f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>',
                (v.x - w / 2, v.y - h / 2, v.x + w / 2, v.y + h / 2))
        if label is not None:
            text(svg, v.x, v.y + 0.5, str(label), size)
        return
    svg.add(f'<circle cx="{v.x:.1f}" cy="{v.y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{width}"/>', (v.x - r, v.y - r, v.x + r, v.y + r))


def draw_ring(svg, v, color, r):
    svg.add(f'<circle cx="{v.x:.1f}" cy="{v.y:.1f}" r="{r:.1f}" fill="none" stroke="{color}" '
            f'stroke-width="2.2"/>', (v.x - r, v.y - r, v.x + r, v.y + r))


def draw_link(svg, a, b, color=LINK, bend=0.25, r=7.0, dash="5,4", width=1.6, marker="link"):
    """Curved arrow a -> b (a suffix link)."""
    dx, dy = b.x - a.x, b.y - a.y
    d = math.hypot(dx, dy) or 1.0
    # bend to the side that is lower in the picture (away from the labels near the root)
    cx = (a.x + b.x) / 2 + (-dy / d) * bend * d
    cy = (a.y + b.y) / 2 + (dx / d) * bend * d
    if cy < (a.y + b.y) / 2 or (abs(cy - (a.y + b.y) / 2) < 1e-6 and cx < (a.x + b.x) / 2):
        cx, cy = a.x + b.x - cx, a.y + b.y - cy
    sx, sy, _, _ = shorten(a.x, a.y, cx, cy, r + 1, 0)
    _, _, ex, ey = shorten(cx, cy, b.x, b.y, 0, r + 2)
    svg.add(f'<path d="M{sx:.1f},{sy:.1f} Q{cx:.1f},{cy:.1f} {ex:.1f},{ey:.1f}" fill="none" '
            f'stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}" '
            f'marker-end="url(#arr-{marker})"/>', (sx, sy, ex, ey))
    # bounding box of the curve: include the midpoint of the Bezier
    svg.grow((sx + 2 * cx + ex) / 4, (sy + 2 * cy + ey) / 4)


def draw_tree(root, *, r=7.0, size=13, square_leaves=False, highlight=(), links=(),
              link_bend=0.25, hide_labels=False, leaf_numbers=False, edge_color=None):
    """Draw a laid-out tree. `highlight` is a set of (parent, child) edges,
    `links` a list of (a, b) pairs drawn as suffix links."""
    svg = Svg()
    hl = set((id(p), id(c)) for p, c in highlight)
    for v in root.nodes():
        for c in v.sorted_children():
            on = (id(v), id(c)) in hl
            col = PATH if on else (edge_color(v, c) if edge_color else INK)
            draw_edge(svg, v, c, color=col, width=3.2 if on else 1.3,
                      label=not hide_labels, size=size, r=r)
    for a, b in links:
        draw_link(svg, a, b, bend=link_bend, r=r)
    for v in root.nodes():
        if square_leaves and v.is_leaf():
            draw_node(svg, v, r=r, fill=v.fill or "#ffffff", square=True, label=v.suffix, size=size - 1)
        else:
            default = INK if (v.is_leaf() and v.path and is_term(v.path[-1])) else "#ffffff"
            draw_node(svg, v, r=r, fill=v.fill or default)
        if v.ring:
            draw_ring(svg, v, v.ring, r + 4)
        if leaf_numbers and v.suffix is not None and v.is_leaf() and not square_leaves:
            text(svg, v.x, v.y + r + size * 0.75, str(v.suffix), size - 2, color=FAINT)
        if v.note:
            text(svg, v.x, v.y + r + size * 0.75, v.note, size - 2, color=FAINT)
    return svg


def panels(drawings, titles=None, cols=4, hgap=40, vgap=30, title_size=15):
    """Arrange several drawings in a grid (each one gets an optional title)."""
    out = Svg()
    rows = [drawings[i:i + cols] for i in range(0, len(drawings), cols)]
    trows = [titles[i:i + cols] for i in range(0, len(drawings), cols)] if titles else None
    y = 0.0
    for ri, row in enumerate(rows):
        x = 0.0
        height = max(d.box[3] - d.box[1] for d in row)
        for ci, d in enumerate(row):
            w = d.box[2] - d.box[0]
            top = y + (title_size * 2 if titles else 0)
            out.include(d, x - d.box[0], top - d.box[1])
            if titles:
                text(out, x + w / 2, y + title_size * 0.6, trows[ri][ci], title_size, weight="bold")
            x += w + hgap
        y += height + (title_size * 2 if titles else 0) + vgap
    return out


def save(svg, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg.render())
    print("wrote", path)
