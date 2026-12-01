#!/usr/bin/env python3
"""Suffix tree (compressed suffix trie) of one or more texts, as SVG.

Examples (figures used in the lecture):
    python suffix_tree.py 'abaaba$' --suffix-links -o suffix-tree.svg
    python suffix_tree.py 'banana$' --suffix-links -o suffix-tree-banana.svg
    python suffix_tree.py at tag gat -o generalized-suffix-tree.svg
    python suffix_tree.py at tag gat --truncate -o generalized-suffix-tree-truncated.svg
    python suffix_tree.py 'mississippi$' --sa -o mississippi-suffix-tree.svg

One text: it should end with $ (then every suffix ends in its own leaf).
Several texts T1 T2 ... Tk: the tree of T1 $1 T2 $2 ... Tk $k (generalized suffix tree);
leaves are colored by text, a color legend is drawn below the tree.

Leaves are squares with the start position of the suffix (in its own text).
  --suffix-links  draw suffix links of the inner nodes (red, dashed)
  --truncate      (several texts) cut every leaf label after its first terminator
  --sa            put all leaves on one row and add the suffix array (= leaf order)
                  and LCP of neighboring suffixes below them
  --query P       highlight the path of P
"""
import argparse

from svgtree import (FAINT, INK, PATH, draw_tree, is_term, layout, save, suffix_link_target,
                     suffix_tree, text, tokenize, walk)

DOC_COLORS = ["#cfe5f7", "#fde2c4", "#d5efd0", "#f2d4e6", "#e6e0f5"]


def lcp(a, b):
    k = 0
    while k < min(len(a), len(b)) and a[k] == b[k]:
        k += 1
    return k


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("texts", nargs="+")
    ap.add_argument("--suffix-links", action="store_true")
    ap.add_argument("--truncate", action="store_true")
    ap.add_argument("--sa", action="store_true")
    ap.add_argument("--query")
    ap.add_argument("-o", "--output", default="suffix-tree.svg")
    a = ap.parse_args()

    if len(a.texts) == 1:
        docs = [tokenize(a.texts[0])]
        tokens = docs[0]
    else:
        docs = [tokenize(t) + [f"${d + 1}"] for d, t in enumerate(a.texts)]
        tokens = [t for doc in docs for t in doc]
    starts = [sum(len(d) for d in docs[:i]) for i in range(len(docs))]

    root = suffix_tree(tokens)
    size = 13
    for v in root.nodes():
        if v.is_leaf():
            d = max(i for i in range(len(docs)) if starts[i] <= v.suffix)
            if a.truncate:
                k = next(i for i, t in enumerate(v.label) if is_term(t))
                v.label = v.label[:k + 1]
            v.suffix, doc = v.suffix - starts[d], d
            if len(docs) > 1:
                v.fill = DOC_COLORS[doc % len(DOC_COLORS)]

    layout(root, dx=36, dy=56)

    hl = []
    if a.query:
        hl, v, matched = walk(root, tokenize(a.query))
        if matched == len(tokenize(a.query)):
            v.ring = PATH

    links = []
    if a.suffix_links:
        for v in root.nodes():
            if v is not root and not v.is_leaf():
                links.append((v, suffix_link_target(root, v)))

    svg = draw_tree(root, square_leaves=True, highlight=hl, links=links, size=size, link_bend=0.3)

    leaves = root.leaves()
    bottom = max(v.y for v in leaves) + 22
    if a.sa:
        # suffix array row: leaves are already in lexicographic order, left to right
        bottom += 30
        left = min(v.x for v in leaves) - 30
        text(svg, left, bottom, "SA", size - 1, anchor="end")
        text(svg, left, bottom + 24, "r", size - 1, color=FAINT, anchor="end")
        text(svg, left, bottom + 50, "LCP", size - 1, anchor="end")
        for r, v in enumerate(leaves):
            svg.add(f'<line x1="{v.x:.1f}" y1="{v.y + 11:.1f}" x2="{v.x:.1f}" y2="{bottom - 12:.1f}" '
                    f'stroke="{FAINT}" stroke-width="1" stroke-dasharray="2,3"/>')
            svg.add(f'<rect x="{v.x - 13:.1f}" y="{bottom - 11:.1f}" width="26" height="22" fill="#ffffff" '
                    f'stroke="{INK}" stroke-width="1.3"/>', (v.x - 13, bottom - 11, v.x + 13, bottom + 11))
            text(svg, v.x, bottom, str(v.suffix), size - 1)
            text(svg, v.x, bottom + 24, str(r), size - 2, color=FAINT)
            if r > 0:
                u = leaves[r - 1]
                x = (u.x + v.x) / 2
                svg.add(f'<circle cx="{x:.1f}" cy="{bottom + 50:.1f}" r="10" fill="#eeeeee"/>')
                text(svg, x, bottom + 50, str(lcp(u.path, v.path)), size - 1)
        bottom += 70
    if len(docs) > 1:
        x = min(v.x for v in root.nodes())
        for d, t in enumerate(a.texts):
            col = DOC_COLORS[d % len(DOC_COLORS)]
            svg.add(f'<rect x="{x:.1f}" y="{bottom + 6:.1f}" width="16" height="16" fill="{col}" '
                    f'stroke="{INK}" stroke-width="1"/>', (x, bottom + 6, x + 16, bottom + 22))
            label = tokenize(t) + [f"${d + 1}"]
            text(svg, x + 22, bottom + 14, label, size, anchor="start")
            x += 22 + 9 * (len(label) + 3)
    save(svg, a.output)


if __name__ == "__main__":
    main()
