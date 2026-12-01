#!/usr/bin/env python3
"""Regenerate all SVG figures of the lecture (run from any directory):

    python make_all.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

FIGURES = [
    # Tries and the predecessor problem
    ["trie.py", "ANA", "ANN", "ANNA", "ANNE", "--query", "ANNC", "-o", "trie-anna.svg"],
    ["trie.py", "ANA", "ANN", "ANNA", "ANNE", "--compress", "-o", "trie-anna-compressed.svg"],
    # Suffix tries
    ["suffix_trie.py", "abaaba$", "--leaf-numbers", "-o", "abaaba-suffix-trie.svg"],
    ["suffix_trie.py", "abaaba", "--mark-suffixes", "-o", "abaaba-suffix-trie-no-dollars.svg"],
    ["suffix_trie.py", "abaaba$", "--link", "aab", "--link", "ab", "--link", "b",
     "-o", "abaaba-suffix-trie-suffix-links.svg"],
    ["suffix_trie_build.py", "abbac", "--from", "4", "-o", "building-tries.svg"],
    ["suffix_trie_build.py", "abbab", "--from", "4", "-o", "boundary-path.svg"],
    ["suffix_trie_build.py", "abaaba$", "--cols", "4", "-o", "building-tries-dollar-at-end.svg"],
    ["suffix_trie.py", "abaaba$", "--query", "baa", "-o", "abaaba-suffix-search-baa.svg"],
    ["suffix_trie.py", "abaaba$", "--query", "ba$", "-o", "abaaba-suffix-trie-suffix.svg"],
    ["suffix_trie.py", "abaaba$", "--query", "aba", "--count", "--leaf-numbers",
     "-o", "abaaba-suffix-trie-count.svg"],
    ["suffix_trie.py", "aaabbb$", "-o", "aaabbb-suffix-trie.svg"],
    # Suffix trees
    ["suffix_tree.py", "abaaba$", "--suffix-links", "-o", "suffix-tree.svg"],
    ["suffix_tree.py", "banana$", "--suffix-links", "-o", "suffix-tree-banana.svg"],
    ["suffix_tree.py", "at", "tag", "gat", "-o", "generalized-suffix-tree.svg"],
    ["suffix_tree.py", "at", "tag", "gat", "--truncate", "-o", "generalized-suffix-tree-truncated.svg"],
    # Problems
    ["suffix_tree.py", "banana", "guanabana", "--truncate", "--query", "bana",
     "-o", "banana-guanabana-suffix-tree.svg"],
    ["suffix_tree.py", "mississippi$", "--sa", "-o", "mississippi-suffix-tree.svg"],
]

for cmd in FIGURES:
    subprocess.run([sys.executable, cmd[0], *cmd[1:]], cwd=HERE, check=True)
