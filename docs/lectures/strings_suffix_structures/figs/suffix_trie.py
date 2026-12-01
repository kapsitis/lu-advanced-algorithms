#!/usr/bin/env python3
"""Suffix trie of one text, as SVG.

Examples (figures used in the lecture):
    python suffix_trie.py 'abaaba$' --leaf-numbers -o abaaba-suffix-trie.svg
    python suffix_trie.py abaaba --mark-suffixes -o abaaba-suffix-trie-no-dollars.svg
    python suffix_trie.py 'abaaba$' --link aab -o abaaba-suffix-trie-suffix-links.svg
    python suffix_trie.py 'abaaba$' --query baa -o abaaba-suffix-search-baa.svg
    python suffix_trie.py 'abaaba$' --query 'ba$' -o abaaba-suffix-trie-suffix.svg
    python suffix_trie.py 'abaaba$' --query aba --count -o abaaba-suffix-trie-count.svg
    python suffix_trie.py 'aaabbb$' -o aaabbb-suffix-trie.svg

Options:
  --query P        highlight the path of P from the root (the node reached is circled)
  --count          also circle (green) all leaves below the node reached by --query
  --link S         draw the suffix link of the node S (repeatable); --all-links draws all
  --mark-suffixes  circle the nodes where suffixes end (useful without $)
  --leaf-numbers   write the start position of each suffix below its leaf
"""
import argparse

from svgtree import (FOUND, PATH, draw_tree, find, layout, save, suffix_link_target,
                     suffix_trie, tokenize, walk)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("text", help="the text; end it with $ to get one leaf per suffix")
    ap.add_argument("--query")
    ap.add_argument("--count", action="store_true")
    ap.add_argument("--link", action="append", default=[])
    ap.add_argument("--all-links", action="store_true")
    ap.add_argument("--mark-suffixes", action="store_true")
    ap.add_argument("--leaf-numbers", action="store_true")
    ap.add_argument("-o", "--output", default="suffix-trie.svg")
    a = ap.parse_args()

    tokens = tokenize(a.text)
    root = suffix_trie(tokens)
    layout(root, dx=30, dy=38)

    hl = []
    if a.query:
        hl, v, matched = walk(root, tokenize(a.query))
        if matched == len(tokenize(a.query)):
            v.ring = PATH
            if a.count:
                for leaf in v.leaves():
                    leaf.ring = FOUND
    if a.mark_suffixes:
        for i in range(len(tokens)):
            find(root, tokens[i:]).ring = PATH

    links = []
    sources = list(root.nodes()) if a.all_links else [find(root, tokenize(s)) for s in a.link]
    for v in sources:
        if v is None:
            raise SystemExit("--link: no such node")
        w = suffix_link_target(root, v)
        if w is not None:
            links.append((v, w))
    save(draw_tree(root, highlight=hl, links=links, leaf_numbers=a.leaf_numbers), a.output)


if __name__ == "__main__":
    main()
