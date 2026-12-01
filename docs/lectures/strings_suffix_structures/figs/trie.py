#!/usr/bin/env python3
"""Trie (or compressed trie) of a set of words, as SVG.

Examples (figures used in the lecture):
    python trie.py ANA ANN ANNA ANNE --query ANNC -o trie-anna.svg
    python trie.py ANA ANN ANNA ANNE --compress -o trie-anna-compressed.svg

Every word gets the terminator $ (disable with --no-dollar); $-leaves are black.
--query P   highlights the path of P from the root. If P falls off the trie,
            the predecessor and successor leaves (largest word < P and smallest
            word > P) are circled in green.
"""
import argparse

from svgtree import (FOUND, PATH, build_trie, compress, draw_tree, layout, save, sym_key,
                     tokenize, walk)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", nargs="+")
    ap.add_argument("--no-dollar", action="store_true", help="do not append $ to the words")
    ap.add_argument("--compress", action="store_true", help="draw a compressed trie")
    ap.add_argument("--query", help="pattern whose path (and predecessor/successor) is shown")
    ap.add_argument("-o", "--output", default="trie.svg")
    a = ap.parse_args()

    words = [tokenize(w) + ([] if a.no_dollar else ["$"]) for w in a.words]
    root = build_trie(words)
    if a.compress:
        compress(root)
    layout(root, dx=44 if a.compress else 34, dy=46 if a.compress else 40)

    hl = []
    if a.query:
        q = tokenize(a.query)
        hl, v, matched = walk(root, q)
        v.ring = PATH
        if matched < len(q) and v.path == q[:matched]:
            # P falls off at node v (not inside an edge): neighbors among v's children
            t = q[matched]
            kids = v.sorted_children()
            left = [c for c in kids if sym_key(c.label[0]) < sym_key(t)]
            right = [c for c in kids if sym_key(c.label[0]) > sym_key(t)]
            if left:
                left[-1].leaves()[-1].ring = FOUND
            if right:
                right[0].leaves()[0].ring = FOUND
    save(draw_tree(root, highlight=hl), a.output)


if __name__ == "__main__":
    main()
