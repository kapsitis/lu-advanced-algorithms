#!/usr/bin/env python3
"""Online construction of a suffix trie: one panel per prefix of the text.

Examples (figures used in the lecture):
    python suffix_trie_build.py abbac --from 4 -o building-tries.svg
    python suffix_trie_build.py abbab --from 4 -o boundary-path.svg
    python suffix_trie_build.py 'abaaba$' --cols 4 -o building-tries-dollar-at-end.svg

Panel k shows SufTrie(T[0:k]). Going from SufTrie(T[0:k-1]) to SufTrie(T[0:k]),
the algorithm walks the boundary path (suffix links from the deepest node,
drawn red) and gives every node on it a new child T[k-1] -- until it reaches a
node that already has such a child. In each panel:
  * blue nodes  -- created in this step,
  * orange node -- the node where the walk stopped ("current"; it already had the child),
  * red arrows  -- the boundary path of the new trie.
--from K starts with the panel for the prefix of length K (drawn without colors).
"""
import argparse

from svgtree import (CURRENT, NEW, draw_tree, find, layout, panels, save, suffix_link_target,
                     suffix_trie, tokenize)


def boundary_links(root, longest):
    links, v = [], longest
    while v is not root:
        w = suffix_link_target(root, v)
        links.append((v, w))
        v = w
    return links


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("text")
    ap.add_argument("--from", dest="start", type=int, default=1, help="first prefix length to draw")
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("-o", "--output", default="suffix-trie-build.svg")
    a = ap.parse_args()

    tokens = tokenize(a.text)
    drawings, titles = [], []
    for k in range(a.start, len(tokens) + 1):
        prev = suffix_trie(tokens[:k - 1])
        root = suffix_trie(tokens[:k])
        layout(root, dx=30, dy=38, size=12)
        if k > a.start or a.start == 1:
            old = {tuple(v.path) for v in prev.nodes()}
            for v in root.nodes():
                if tuple(v.path) not in old:
                    v.fill = NEW
            c = tokens[k - 1]
            # walk the old boundary path: the first suffix s that already had child c
            for i in range(k):  # i = k-1 is the empty suffix (the root)
                s = tokens[i:k - 1]
                if find(prev, s + [c]) is not None:
                    find(root, s).fill = CURRENT
                    break
        drawings.append(draw_tree(root, links=boundary_links(root, find(root, tokens[:k])),
                                  r=6, size=12, link_bend=0.3))
        titles.append("".join(tokens[:k]))
    save(panels(drawings, titles, cols=a.cols), a.output)


if __name__ == "__main__":
    main()
