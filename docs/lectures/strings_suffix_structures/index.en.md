---
layout: default
title: "Suffix Trees and Suffix Arrays"
lang: en
permalink: /lectures/strings_suffix_structures/en/
---
# 14. Suffix Trees and Suffix Arrays

This chapter covers data structures that let us quickly search for many different patterns in one and the same text:

1. Tries and compressed tries.
2. Suffix tries and suffix trees; their applications.
3. Generalized suffix trees and document retrieval.
4. Suffix arrays and the LCP array: searching, construction, building a suffix tree from them; LCA and RMQ queries in constant time.
5. The FM-index: searching in the Burrows–Wheeler transform.
6. LZ77 compression with a suffix array.

Throughout the chapter, positions in a text are numbered from $0$, and $T[i:]$ is the suffix of the text $T$ that starts at position $i$ (as in Python). The length of the text is $n = \lvert T\rvert$.

## One-Time and Repeated Searching

**The string searching problem:** Given two strings (a text $T$ and a pattern $P$) over some alphabet $\Sigma$, find some or all shifts at which $P$ matches $T$ (or count them). We also want to find overlapping occurrences of the pattern. (Variants: searching for regular expressions or other patterns, approximate matching.)

**Algorithms for one-time searching:**

* The Knuth–Morris–Pratt algorithm
* The Boyer–Moore algorithm
* The Rabin–Karp algorithm

They preprocess the *pattern* -- compute the prefix function, the good suffix and bad character tables, or the hash value of the pattern (see [13. String Searching]({{ '/lectures/strings_search/' | relative_url }})). The KMP algorithm always runs in time $O(\lvert T\rvert + \lvert P\rvert)$; the Rabin–Karp algorithm does so on average, while the Boyer–Moore algorithm in practice often reads only part of the text, although the worst case of its simplest variant is $O(\lvert T\rvert \cdot \lvert P\rvert)$.

**Repeated searching (a data structure problem):** The problem is identical, but reversed: the text document $T$ does not change, and we must search it for all kinds of patterns $P$. Therefore we preprocess the *text* $T$ and then answer queries with different patterns $P$.

* We want to spend $O(\lvert P\rvert + k)$ time on one search, where $k$ is the number of occurrences found (the pattern has to be read once, and every occurrence has to be output), rather than $O(\lvert T\rvert )$ time (running through the whole text again every time).
* We want $O(\lvert T\rvert )$ space, so that we do not have to store a data structure much larger than the text itself.

## Tries

* A trie is a tree that does not store complete keys (as a binary search tree does) but splits each key into smaller parts using its structure. It is a rooted tree whose edges are labeled with letters of the alphabet $\Sigma$.
* For strings, a trie processes the search string letter by letter: every node corresponds to the string read along the path from the root to that node.
* Suffix tries let us answer several interesting queries.
* To keep tries from taking too much space, they are compressed, which gives *suffix trees*.

### The Predecessor Problem

**Problem:** The predecessor problem ([Predecessor problem](https://en.wikipedia.org/wiki/Predecessor_problem)): Given text pieces $T_1<T_2 <\ldots <T_k$ (sorted alphabetically) and a search pattern $P$, find the predecessor and the successor:

* $\text{predecessor}(P)$ - the largest index $i$ such that $T_i \leq P$.
* $\text{successor}(P)$ - the smallest index $j$ such that $T_j \geq P$.

The predecessor problem is useful in practice: we type a prefix of a string and want to see the book title that comes right before or after it in an alphabetical catalog.

Do binary search trees solve it? We can sort the strings or build a binary search tree, but this is inefficient, because comparing two strings can take a long time.

Therefore the strings $T_i$ are represented as paths in a trie from the root to a leaf. A new symbol (a dollar $\mathtt{\\$}$) that does not belong to the alphabet and is smaller than all letters is appended to every string. Then no string ends in an internal node (even if it is a prefix of another string), and the strings correspond to the leaves of the trie.

**Example:** The trie for the strings $\lbrace \mathtt{ANA}, \mathtt{ANN}, \mathtt{ANNA}, \mathtt{ANNE} \rbrace$ is built over the 4-letter alphabet $\mathtt{\\$} < \mathtt{A} < \mathtt{E} < \mathtt{N}$ (in the figure, the $\mathtt{\\$}$-leaves are black; the children of every node are sorted alphabetically from left to right). We search for the pattern $P = \mathtt{ANNC}$: we read $\mathtt{ANN}$, but the node $\mathtt{ANN}$ has no child $\mathtt{C}$ -- the pattern "falls off" the trie (blue circle). Of this node's children, $\mathtt{\\$}$ and $\mathtt{A}$ are smaller than $\mathtt{C}$, while $\mathtt{E}$ is larger. The predecessor is the maximum leaf in the nearest smaller subtree ($\mathtt{ANNA}$), the successor is the minimum leaf in the nearest larger subtree ($\mathtt{ANNE}$); both are marked with green circles.

<img
  alt="Trie for the strings ANA, ANN, ANNA, ANNE and a search for the pattern ANNC"
  src="{{ '/lectures/strings_suffix_structures/figs/trie-anna.svg' | relative_url }}"
  style="width: 100%; max-width: 180px; border:none; background-color:#FFFFFF;"
/>

If every node stores the minimum and maximum leaf of its subtree, the predecessor and the successor can be found in $O(\lvert P\rvert)$ steps (if the children are stored in an array).

### How to Represent Trie Nodes

If the alphabet $\Sigma$ is large, it matters how the children of a trie node are stored. Typical solutions are an array, a tree and a hash table. Here $\lvert T\rvert = \lvert T_1\rvert +\ldots +\lvert T_k\rvert$ (the total length of all texts):

| Node representation | Query time | Space |
| --- | --- | --- |
| Array (of length $\lvert\Sigma\rvert$) | $O(\lvert P\rvert)$ | $O(\lvert T\rvert \cdot \lvert\Sigma\rvert)$ |
| Binary search tree | $O(\lvert P\rvert \log \lvert\Sigma\rvert)$ | $O(\lvert T\rvert)$ |
| Hash table | $O(\lvert P\rvert)$ | $O(\lvert T\rvert)$ |
| Van Emde Boas tree (vEB tree) | $O(\lvert P\rvert \cdot \log \log \lvert\Sigma\rvert)$ | $O(\lvert T\rvert)$ |
| Trays | $O(\lvert P\rvert + \log \lvert\Sigma\rvert)$ | $O(\lvert T\rvert)$ |

A hash table is the best of both worlds (query $O(\lvert P\rvert )$ and space $O(\lvert T\rvert )$), yet it does not solve the predecessor problem, because it scrambles the order of the letters.

Martin Farach-Colton used the LCA (lowest common ancestor, see below) and a weight-balanced binary search tree (the weight of every node is the number of leaves among its descendants). This achieves $O(\lvert P\rvert  + \log_2 k)$ time, where $k$ is the number of texts.

### Compressed Tries

In a compressed trie, every path without branching is replaced by a single edge labeled with a string (the figure shows the same trie as in the previous example). All nodes except the root and the leaves branch, so $k$ strings give $k$ leaves and at most $k-1$ internal nodes, or $O(k)$ nodes in total.

<img
  alt="Compressed trie for the strings ANA, ANN, ANNA, ANNE"
  src="{{ '/lectures/strings_suffix_structures/figs/trie-anna-compressed.svg' | relative_url }}"
  style="width: 100%; max-width: 210px; border:none; background-color:#FFFFFF;"
/>

Searching works as in an uncompressed trie, except that the pattern is compared with the edge string letter by letter -- the pattern can also "fall off the tree" in the middle of an edge. The edge strings need not be stored separately: a reference to the place in the text where they occur is enough (see suffix trees).

## Suffix Tries

**Definition:** The *suffix trie* of a text $T$ is the trie that contains all suffixes $T[i:]$ of $T$. A special symbol is appended to the end of the text -- a dollar $\mathtt{\\$}$, which does not belong to the alphabet and is smaller than all letters. Then every suffix ends with $\mathtt{\\$}$, and every suffix has its own leaf.

The figure shows the suffix trie of the text $\mathtt{abaaba\\$}$: the black leaves are the ends of the suffixes, and below every leaf is the starting position $i$ of its suffix.

<img
  alt="Suffix trie of the text abaaba$"
  src="{{ '/lectures/strings_suffix_structures/figs/abaaba-suffix-trie.svg' | relative_url }}"
  style="width: 100%; max-width: 270px; border:none; background-color:#FFFFFF;"
/>

**Why the dollar is needed:** Without the dollar, there would no longer be a 1:1 correspondence between the leaves of the tree and the suffixes, and some applications would become impossible (we could not tell whether a string is a suffix or an internal substring). The figure shows the suffix trie of the text $\mathtt{abaaba}$ without a dollar; the nodes where suffixes end are circled. The suffixes $\mathtt{a}$, $\mathtt{ba}$ and $\mathtt{aba}$ are prefixes of longer suffixes, so they end in internal nodes. From now on we use $\mathtt{\\$}$ everywhere.

<img
  alt="Suffix trie of the text abaaba without a dollar"
  src="{{ '/lectures/strings_suffix_structures/figs/abaaba-suffix-trie-no-dollars.svg' | relative_url }}"
  style="width: 100%; max-width: 130px; border:none; background-color:#FFFFFF;"
/>

### Suffix Links

* Every leaf corresponds to one suffix.
* Every node corresponds to some substring of the text $T$ (i.e. to a prefix of some suffix).
* If a node corresponds to the string $c\alpha$ (where $c$ is a letter and $\alpha$ is a string), its *suffix link* points to the node that corresponds to the string $\alpha$ (the first letter deleted). Such a node always exists: if $c\alpha$ is a substring of $T$, then $\alpha$ is also a substring of $T$. The root (the empty string) has no suffix link.

**Example:** In the suffix trie of the word $\mathtt{abaaba}$, the suffix link of the node $\mathtt{aab}$ points to $\mathtt{ab}$, its link points to $\mathtt{b}$, and that one's link points to the root (the red arrows in the figure). Following suffix links, we visit all suffixes of a string, from the longest one to the empty one.

<img
  alt="Suffix links aab, ab, b in the suffix trie of the text abaaba$"
  src="{{ '/lectures/strings_suffix_structures/figs/abaaba-suffix-trie-suffix-links.svg' | relative_url }}"
  style="width: 100%; max-width: 270px; border:none; background-color:#FFFFFF;"
/>

### Building a Suffix Trie Letter by Letter

A suffix trie can be built by appending the letters of the text one at a time. When $\textsf{SufTrie}(s)$ is turned into $\textsf{SufTrie}(sc)$, every suffix of the string $s$ (including the empty one) must get a child $c$, unless it already has one. The nodes of all suffixes of $s$ lie on one path along suffix links -- from the longest suffix (the string $s$ itself) to the root. This path is called the *boundary path*.

On the left of the figure is $\textsf{SufTrie}(\mathtt{abba})$ with its boundary path (red arrows), on the right is $\textsf{SufTrie}(\mathtt{abbac})$. The blue nodes are new: the letter $\mathtt{c}$ did not occur in the text before, so a child $\mathtt{c}$ must be added to every node of the boundary path, including the root.

<img
  alt="Suffix tries SufTrie(abba) and SufTrie(abbac)"
  src="{{ '/lectures/strings_suffix_structures/figs/building-tries.svg' | relative_url }}"
  style="width: 100%; max-width: 340px; border:none; background-color:#FFFFFF;"
/>

**Stopping early:** We only need to walk the boundary path up to the first node (*current*) that already has a child $c$. All shorter suffixes then have a child $c$ as well: if $x\alpha c$ is a substring, so is $\alpha c$. In the figure, $\textsf{SufTrie}(\mathtt{abba})$ is turned into $\textsf{SufTrie}(\mathtt{abbab})$: the nodes $\mathtt{abba}$, $\mathtt{bba}$ and $\mathtt{ba}$ get new children $\mathtt{b}$, but the node $\mathtt{a}$ (orange) already has a child $\mathtt{b}$, and the walk stops.

<img
  alt="The walk along the boundary path stops at the node a: SufTrie(abba) and SufTrie(abbab)"
  src="{{ '/lectures/strings_suffix_structures/figs/boundary-path.svg' | relative_url }}"
  style="width: 100%; max-width: 270px; border:none; background-color:#FFFFFF;"
/>

The new nodes must also be connected with suffix links. In the pseudocode, $\textit{link}(v)$ is the suffix link of the node $v$ ($\textit{link}(\text{root}) = \bot$), and $\textit{longest}$ is the node that corresponds to the whole text $s$ processed so far:

$\textsf{SufTrieAppend}(c)$ $\quad$ *// turns $\textsf{SufTrie}(s)$ into $\textsf{SufTrie}(sc)$*
1. $v = \textit{longest}$; $\;\textit{prev} = \bot$
2. **while** $v \neq \bot$ **and** node $v$ has no child $c$:
3. $\quad w$ = a new child of node $v$ with the letter $c$
4. $\quad$ **if** $\textit{prev} \neq \bot$: $\;\textit{link}(\textit{prev}) = w$
5. $\quad$ **if** $v = \textit{longest}$: $\;\textit{newLongest} = w$
6. $\quad \textit{prev} = w$; $\;v = \textit{link}(v)$
7. **if** $v = \bot$: $\;\textit{link}(\textit{prev}) = \text{root}$; $\;$ **else** $\textit{link}(\textit{prev}) = \textit{child}(v, c)$ $\quad$ *// the child of node $v$ with the letter $c$*
8. $\textit{longest} = \textit{newLongest}$

The time of one step is proportional to the number of new nodes, so the whole trie is built in time proportional to its size. But the size of a suffix trie can be $O(n^2)$ (see below).

**One complete example:** Building the suffix trie of the text $\mathtt{abaaba\\$}$ by appending letters one at a time. In every step the blue nodes are new, the orange node is the node *current* where the walk stopped (if it stopped before the root), and the red arrows are the boundary path of the new trie. In the last step the letter $\mathtt{\\$}$ is new, so it is added to all suffixes, and every suffix ends in a leaf.

<img
  alt="Building the suffix trie of the text abaaba$ letter by letter"
  src="{{ '/lectures/strings_suffix_structures/figs/building-tries-dollar-at-end.svg' | relative_url }}"
  style="width: 100%; max-width: 560px; border:none; background-color:#FFFFFF;"
/>

## Applications of Suffix Tries

**Substring check:** Check whether a string $Q$ is a substring of the text $T$. Start at the root of the trie and follow the letters of the pattern $Q$. If all of it can be read in the trie without "falling off", then $Q$ is a substring of $T$. Once the suffix trie is built, a query takes $O(\lvert Q\rvert )$ time, even if the text is very long.

**Example:** Is $\mathtt{baa}$ a substring of $\mathtt{abaaba}$? The path $\mathtt{b}, \mathtt{a}, \mathtt{a}$ can be read (shown in blue in the figure), so it is.

<img
  alt="Searching for the substring baa in a suffix trie"
  src="{{ '/lectures/strings_suffix_structures/figs/abaaba-suffix-search-baa.svg' | relative_url }}"
  style="width: 100%; max-width: 270px; border:none; background-color:#FFFFFF;"
/>

**Suffix check:** Check whether a string $Q$ is a suffix of the text $T$. It is if and only if $Q\mathtt{\\$}$ can be read in the trie, i.e. a $\mathtt{\\$}$ edge leads from the node $Q$ to a leaf.

**Example:** Are $\mathtt{ba}$ and $\mathtt{baa}$ suffixes of $\mathtt{abaaba}$? The string $\mathtt{ba\\$}$ can be read (figure), so $\mathtt{ba}$ is a suffix. But only the edge $\mathtt{b}$ leaves the node $\mathtt{baa}$ (see the previous figure), so $\mathtt{baa}$ is not a suffix.

<img
  alt="Suffix check: the path ba$ in a suffix trie"
  src="{{ '/lectures/strings_suffix_structures/figs/abaaba-suffix-trie-suffix.svg' | relative_url }}"
  style="width: 100%; max-width: 270px; border:none; background-color:#FFFFFF;"
/>

**Counting occurrences:** Count how many times a pattern $Q$ occurs in the text $T$. Follow the path of the pattern $Q$ from the root. If we fall off the trie, the answer is $0$; otherwise the number of occurrences is the number of leaves below the node reached, and the leaf numbers are the positions of the occurrences.

**Example:** How many times does $\mathtt{aba}$ occur in the text $\mathtt{abaaba}$? There are $2$ leaves below the node $\mathtt{aba}$ (green circles) -- occurrences at positions $0$ and $3$.

<img
  alt="Counting the occurrences of the pattern aba in a suffix trie"
  src="{{ '/lectures/strings_suffix_structures/figs/abaaba-suffix-trie-count.svg' | relative_url }}"
  style="width: 100%; max-width: 270px; border:none; background-color:#FFFFFF;"
/>

**Longest repeat:** Find the longest substring that occurs in the text $T$ at least twice. We need the deepest node with at least $2$ leaves below it. In the text $\mathtt{abaaba}$ it is $\mathtt{aba}$ (see the previous figure).

**Smallest suffix:** Find the lexicographically (alphabetically) smallest non-empty suffix. From the root, follow the edge with the smallest letter that is not $\mathtt{\\$}$, and after that, at every node, follow the smallest edge (the $\mathtt{\\$}$ edge, if there is one). In the text $\mathtt{abaaba}$ it is the suffix $\mathtt{a}$. (If we also took $\mathtt{\\$}$ in the first step, we would get the empty suffix.)

## Suffix Trees

**The worst case for tries:**

* For the string $S = \mathtt{a}^n\mathtt{b}^n$, the distinct substrings are all strings $\mathtt{a}^i\mathtt{b}^j$ with $0 \leq i, j \leq n$; there are $(n+1)^2$ of them (including the empty string), and the suffix trie has at least as many nodes.
* In general, a string of length $n$ has at most $n(n+1)/2 + 1$ distinct substrings, i.e. $O(n^2)$, and there can be that many.
* For texts found in practice, the size of the trie also grows quadratically (usually a little more slowly than in the worst case), and the memory used is enormous.

<img
  alt="Suffix trie of the text aaabbb$"
  src="{{ '/lectures/strings_suffix_structures/figs/aaabbb-suffix-trie.svg' | relative_url }}"
  style="width: 100%; max-width: 270px; border:none; background-color:#FFFFFF;"
/>

**Suffix trees:** These are compressed suffix tries.

* Paths without choices are compressed (as in a compressed trie).
* A text of length $n$ (including $\mathtt{\\$}$) has $n$ leaves, and every internal node except possibly the root branches.
* Therefore there are fewer internal nodes than leaves, and the total number of nodes is less than $2n$.
* Edge strings are not written out but stored as a pair of indices into the text $T$, so the space used is $O(n)$.
* Ukkonen's algorithm (*Esko Ukkonen*, 1995) builds a suffix tree in $O(n)$ time (for a fixed alphabet). It is the compressed variant of the suffix trie construction algorithm described above: it also appends letters one at a time, walks the boundary path with suffix links and stops at the node *current*, but it does not create nodes inside compressed edges. Another way is to build the suffix array and the LCP array and obtain the suffix tree from them (see below).

Suffix links of internal nodes are also defined in a suffix tree: if $c\alpha$ is an internal node (at least two edges leave it, for example $c\alpha x$ and $c\alpha y$), then $\alpha$ is also an internal node.

<img
  alt="Suffix tree of the text abaaba$ with suffix links"
  src="{{ '/lectures/strings_suffix_structures/figs/suffix-tree.svg' | relative_url }}"
  style="width: 100%; max-width: 380px; border:none; background-color:#FFFFFF;"
/>

*Suffix tree of the text $\mathtt{abaaba\\$}$ (the same trie as at the beginning of the section, only compressed). The squares contain the starting positions of the suffixes; the red arrows are the suffix links of the internal nodes.*

**Example:** For the text $\mathtt{banana}$, we append the dollar sign only once -- at the end of the text. Then it is at the end of every suffix:

```text
banana$
0123456
```

The suffix $T[6:] = \mathtt{\\$}$ is a separate leaf; the empty suffix corresponds to the root and is not stored separately.

<img
  alt="Suffix tree of the text banana$ with suffix links"
  src="{{ '/lectures/strings_suffix_structures/figs/suffix-tree-banana.svg' | relative_url }}"
  style="width: 100%; max-width: 380px; border:none; background-color:#FFFFFF;"
/>

In this tree we can search for $\mathtt{nan}$, $\mathtt{an}$ or even $\mathtt{ana}$ (two overlapping occurrences at positions $1$ and $3$). A pattern $P$ is found in $O(\lvert P\rvert)$ time (for a fixed alphabet), regardless of the length of the text.

### Applications of Suffix Trees

**Definitions:** The *letter depth* of a node is the length of the string read along the path from the root to the node. The *lowest common ancestor* (LCA) of two tree nodes is the deepest node that is an ancestor of both -- the place where their paths from the root diverge. After $O(n)$ preprocessing of the tree, the LCA can be found in $O(1)$ time (see "LCA and RMQ in Constant Time" in the section "Suffix Arrays").

* **Searching and counting.** A search for the pattern $P$ ends at a node (or in the middle of an edge); the leaves of the subtree are all occurrences of $P$ in the text $T$. If every node stores its number of leaves, the number of occurrences is known in $O(\lvert P\rvert)$ time. If the leaves are linked from left to right in a linked list and every node stores a pointer to the first leaf of its subtree, the first $k$ occurrences can be output in $O(\lvert P\rvert + k)$ time. For large alphabets, trays give a search time of $O(\lvert P\rvert  + \log_2 \lvert \Sigma\rvert )$.
* **Longest repeated substring.** If $T$ is a very long document (for example, the Merriam-Webster dictionary), find the longest substring that occurs in it at least twice: find the internal node with the largest letter depth.
* **Longest common prefix of two suffixes.** Given two suffixes (positions $i$ and $j$ in the text), find how long a prefix they share. This can be done in constant time -- find the lowest common ancestor of the two leaves; its letter depth is the longest common prefix:

  $$
  \mathrm{lcp}(T[i:], T[j:]) = \text{letter depth}\left(\mathrm{LCA}(i, j)\right).
  $$

* **All occurrences of the substring $T[i:j]$.** The pattern $T[i:j]$ need not be searched for from the root: climb up from the leaf $i$ to the highest ancestor whose letter depth is at least $j-i$; the leaves of its subtree are all occurrences. This is a *weighted level ancestor query*. With *jump pointers* -- pointers to the ancestors $1, 2, 4, 8, \ldots$ levels higher -- it is answered in $O(\log n)$ time, and with more complex data structures (for example, *ladder decomposition*) in almost constant time.

### Generalized Suffix Trees

Several documents are represented by concatenating them into one text and appending a separate dollar sign after each of them:

$$
T = T_1\mathtt{\$}_1T_2\mathtt{\$}_2\cdots{}T_k\mathtt{\$}_k.
$$

Different dollars ($\mathtt{\\$}_1 < \mathtt{\\$}_2 < \ldots$, all smaller than the letters) are used so that every suffix ends with a unique symbol and we can tell from a leaf which document it belongs to.

**Example:** The words $\mathtt{at}$, $\mathtt{tag}$, $\mathtt{gat}$. Form the concatenation $\mathtt{at\\$_1tag\\$_2gat\\$_3}$ and build its suffix tree. The leaves are colored by the document in which the suffix starts; the squares contain the starting position of the suffix in that document.

<img
  alt="Generalized suffix tree for the words at, tag, gat"
  src="{{ '/lectures/strings_suffix_structures/figs/generalized-suffix-tree.svg' | relative_url }}"
  style="width: 100%; max-width: 820px; border:none; background-color:#FFFFFF;"
/>

The text after the first dollar already belongs to the next document and is not needed for searching. Therefore, for every leaf, we drop the text after the first $\mathtt{\\$}_i$ symbol; the structure of the tree does not change, because the strings of internal nodes contain no dollars.

<img
  alt="Generalized suffix tree for the words at, tag, gat without the text after the first dollar"
  src="{{ '/lectures/strings_suffix_structures/figs/generalized-suffix-tree-truncated.svg' | relative_url }}"
  style="width: 100%; max-width: 520px; border:none; background-color:#FFFFFF;"
/>

**Longest common substring:** Find the longest common substring of the texts $S$ and $T$ (of lengths $n_1$ and $n_2$).

* Build the generalized suffix tree of the text $S\mathtt{\\$}_1T\mathtt{\\$}_2$ in time $O(n_1 + n_2)$.
* Find the node with the largest letter depth that has below it both leaves ending with $\mathtt{\\$}_1$ and leaves ending with $\mathtt{\\$}_2$. Its string is the longest common substring.
* This is more efficient than dynamic programming, which takes $O(n_1 \cdot n_2)$ time (see Problem 14.1).

### Document Retrieval

How do we find all documents that contain a given pattern? In a generalized suffix tree we can find all occurrences of the pattern. But what happens if two documents match the pattern, and it occurs a billion times in one document but only once in the other?

**The document retrieval problem:** List all documents that contain the pattern $P$ in time $O(\lvert P\rvert  + k')$, where $k' \leq k$ is the number of documents that contain the pattern (not the number of occurrences).

**Algorithm** (*S. Muthukrishnan*, 2002):

1. Build the generalized suffix tree and number its leaves from left to right: $r = 0, 1, \ldots, N-1$. For every leaf $r$, store the number of its document $D[r]$ and $\textit{prev}[r]$ -- the number of the previous leaf of the same document (or $-1$ if there is none). In this way, the leaves of one document form a linked list.
2. Find the pattern $P$ in the tree. The leaves below the node reached form an interval $[s, e]$ (every node stores the numbers of its first and last leaf).
3. For every document that occurs in the interval, its *first* leaf in the interval is exactly the leaf $r$ with $\textit{prev}[r] < s$. So we must find all $r \in [s, e]$ with $\textit{prev}[r] < s$.
4. With a range minimum query (RMQ; after preprocessing the array, it takes $O(1)$ time, see "LCA and RMQ in Constant Time") find $m$ -- the position with the smallest $\textit{prev}[m]$ in the interval $[s, e]$. If $\textit{prev}[m] \geq s$, there are no new documents in this interval. Otherwise output the document $D[m]$ and repeat the same recursively for the intervals $[s, m-1]$ and $[m+1, e]$.

Every RMQ query either outputs a new document or ends one branch of the recursion, so there are $O(k')$ queries, and the total time is $O(\lvert P\rvert + k')$.

**Example:** The documents $\mathtt{banana}$ and $\mathtt{guanabana}$, the pattern $P = \mathtt{ana}$. The leaves below the node $\mathtt{ana}$ form the interval $[5, 8]$ ($s = 5$):

| $r$ | Suffix (up to the first dollar) | $D[r]$ | $\textit{prev}[r]$ |
| --- | --- | --- | --- |
| $5$ | $\mathtt{ana\\$_1}$ | $1$ | $2$ |
| $6$ | $\mathtt{ana\\$_2}$ | $2$ | $4$ |
| $7$ | $\mathtt{anabana\\$_2}$ | $2$ | $6$ |
| $8$ | $\mathtt{anana\\$_1}$ | $1$ | $5$ |

The minimum in the interval $[5, 8]$ is $\textit{prev}[5] = 2 < 5$: output document $1$; the left interval $[5, 4]$ is empty. In the interval $[6, 8]$ the minimum is $\textit{prev}[6] = 4 < 5$: output document $2$. In the interval $[7, 8]$ the minimum is $\textit{prev}[8] = 5 \geq 5$ -- stop. The pattern has $4$ occurrences but only $2$ documents, and they were found with $3$ RMQ queries.

## Suffix Arrays

The leaves of a suffix tree, listed from left to right (visiting the children of every node in alphabetical order), form the *suffix array*.

**Definition:** The *suffix array* $SA$ is the list of the starting indices of all suffixes of the text $T$, sorted in the alphabetical order of the suffixes. The suffixes themselves need not be written out (that would take $O(n^2)$ space) -- the indices are enough.

**Definition:** The *LCP array* contains the lengths of the longest common prefixes of two suffixes that are adjacent in the suffix array:

$$
LCP[r] = \mathrm{lcp}\left(T[SA[r-1]:],\; T[SA[r]:]\right), \quad 1 \leq r < n.
$$

**Example:** For the text $\mathtt{banana\\$}$, the suffix array is $[6, 5, 3, 1, 0, 4, 2]$:

| $r$ | $SA[r]$ | Suffix $T[SA[r]:]$ | $LCP[r]$ |
| --- | --- | --- | --- |
| $0$ | $6$ | $\mathtt{\\$}$ | -- |
| $1$ | $5$ | $\mathtt{a\\$}$ | $0$ |
| $2$ | $3$ | $\mathtt{ana\\$}$ | $1$ |
| $3$ | $1$ | $\mathtt{anana\\$}$ | $3$ |
| $4$ | $0$ | $\mathtt{banana\\$}$ | $0$ |
| $5$ | $4$ | $\mathtt{na\\$}$ | $0$ |
| $6$ | $2$ | $\mathtt{nana\\$}$ | $2$ |

Compare this with the suffix tree of the text $\mathtt{banana\\$}$: the leaves from left to right are $6, 5, 3, 1, 0, 4, 2$, and $LCP[r]$ is the letter depth of the LCA of adjacent leaves.

**Claim:** If the suffixes $T[SA[r_1]:]$ and $T[SA[r_2]:]$ are in rows $r_1 < r_2$ of the suffix array, then

$$
\mathrm{lcp}\left(T[SA[r_1]:],\; T[SA[r_2]:]\right) = \min\left(LCP[r_1+1], LCP[r_1+2], \ldots, LCP[r_2]\right).
$$

So, moving away from some row of the suffix array, the common prefix with its suffix can only get shorter.

### Searching in a Suffix Array

All suffixes that start with the pattern $P$ (of length $m$) occupy one contiguous interval of rows $[sp, ep)$ in the suffix array, because the suffixes are sorted alphabetically. The ends of this interval are found with two binary searches; in every step, the pattern is compared with the first $m$ letters of a suffix, $T[SA[\textit{mid}]:SA[\textit{mid}]+m]$.

$\textsf{SA-Search}(P)$
1. $lo = 0$; $\;hi = n$ $\quad$ *// $sp$ -- the first row whose suffix (its first $m$ letters) is $\geq P$*
2. **while** $lo < hi$:
3. $\quad \textit{mid} = \lfloor (lo + hi)/2 \rfloor$
4. $\quad$ **if** $T[SA[\textit{mid}]:SA[\textit{mid}]+m] < P$: $\;lo = \textit{mid} + 1$ $\;$ **else** $hi = \textit{mid}$
5. $sp = lo$; $\;hi = n$ $\quad$ *// $ep$ -- the first row whose suffix (its first $m$ letters) is $> P$*
6. **while** $lo < hi$:
7. $\quad \textit{mid} = \lfloor (lo + hi)/2 \rfloor$
8. $\quad$ **if** $T[SA[\textit{mid}]:SA[\textit{mid}]+m] \leq P$: $\;lo = \textit{mid} + 1$ $\;$ **else** $hi = \textit{mid}$
9. $ep = lo$; **return** $[sp, ep)$ $\quad$ *// the number of occurrences is $ep - sp$; if $sp = ep$, the pattern does not occur*

**Example:** We search for $P = \mathtt{ana}$ in the text $\mathtt{banana\\$}$ ($SA = [6, 5, 3, 1, 0, 4, 2]$).

| Search | $[lo, hi)$ | $\textit{mid}$ | $T[SA[\textit{mid}]:]$ | First $3$ letters compared with $\mathtt{ana}$ |
| --- | --- | --- | --- | --- |
| $sp$ | $[0, 7)$ | $3$ | $\mathtt{anana\\$}$ | $\mathtt{ana} \geq \mathtt{ana}$, so $hi = 3$ |
| $sp$ | $[0, 3)$ | $1$ | $\mathtt{a\\$}$ | $\mathtt{a\\$} < \mathtt{ana}$, so $lo = 2$ |
| $sp$ | $[2, 3)$ | $2$ | $\mathtt{ana\\$}$ | $\mathtt{ana} \geq \mathtt{ana}$, so $hi = 2$; $\;sp = 2$ |
| $ep$ | $[2, 7)$ | $4$ | $\mathtt{banana\\$}$ | $\mathtt{ban} > \mathtt{ana}$, so $hi = 4$ |
| $ep$ | $[2, 4)$ | $3$ | $\mathtt{anana\\$}$ | $\mathtt{ana} \leq \mathtt{ana}$, so $lo = 4$; $\;ep = 4$ |

The interval is $[2, 4)$: the pattern occurs at positions $SA[2] = 3$ and $SA[3] = 1$ (backward search finds the same interval in the section "The FM-Index").

**Time:** $O(\log n)$ steps, each with at most $m$ letter comparisons, $O(m \log n)$ in total. A speedup: store $l$ and $r$ -- how long a prefix $P$ shares with the outermost suffixes of the interval $[lo, hi)$. All suffixes between them share at least $\min(l, r)$ letters with $P$ (they are sorted), so the comparison can start at letter $\min(l, r)$. In practice the search then takes $O(m + \log n)$, but in the worst case still $O(m \log n)$. Udi Manber and Gene Myers (1990) precompute $2n$ more LCP values (between suffixes that can be $lo$, $\textit{mid}$ and $hi$ in the binary search) and guarantee $O(m + \log n)$. For comparison: a suffix tree gives $O(m)$, but takes several times more memory.

### Building the Suffix Array and the LCP Array

**Naively:** Sort the suffixes with an ordinary sorting algorithm (as in the Python code of Problem 14.2). Comparing two suffixes can take $O(n)$ letter comparisons (for example, in the text $\mathtt{aaa\ldots{}a\\$}$), so the worst-case time is $O(n^2 \log n)$.

**Prefix doubling** (Udi Manber, Gene Myers, 1990): Let $\textit{rank}_k[i]$ denote the place (rank) of the string $T[i:i+k]$ among all distinct strings of $k$ letters in the text; strings that extend past the end of the text are shorter, and the dollar ensures that they are sorted correctly too. The main idea: $T[i:i+2k]$ is made of two strings of $k$ letters, $T[i:i+k]$ and $T[i+k:i+2k]$, therefore

$$
T[i:i+2k] < T[j:j+2k] \iff \left(\textit{rank}_k[i], \textit{rank}_k[i+k]\right) < \left(\textit{rank}_k[j], \textit{rank}_k[j+k]\right)
$$

(the pairs are compared lexicographically; if $i + k \geq n$, the second element is $-1$).

1. $\textit{rank}_1[i]$ is the place of the letter $T[i]$ in the alphabet.
2. While some rank repeats: sort the pairs $(\textit{rank}_k[i], \textit{rank}_k[i+k])$ and number the distinct pairs $0, 1, 2, \ldots$ -- these are $\textit{rank}_{2k}[i]$; $k = 2k$.
3. When all ranks are distinct, $SA[\textit{rank}[i]] = i$.

**Example:** $T = \mathtt{banana\\$}$, ranks of the letters: $\mathtt{\\$} = 0$, $\mathtt{a} = 1$, $\mathtt{b} = 2$, $\mathtt{n} = 3$.

| $i$ | $0$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| $T[i]$ | $\mathtt{b}$ | $\mathtt{a}$ | $\mathtt{n}$ | $\mathtt{a}$ | $\mathtt{n}$ | $\mathtt{a}$ | $\mathtt{\\$}$ |
| $\textit{rank}_1[i]$ | $2$ | $1$ | $3$ | $1$ | $3$ | $1$ | $0$ |
| pair $(\textit{rank}_1[i], \textit{rank}_1[i+1])$ | $(2,1)$ | $(1,3)$ | $(3,1)$ | $(1,3)$ | $(3,1)$ | $(1,0)$ | $(0,-1)$ |
| $\textit{rank}_2[i]$ | $3$ | $2$ | $4$ | $2$ | $4$ | $1$ | $0$ |
| pair $(\textit{rank}_2[i], \textit{rank}_2[i+2])$ | $(3,4)$ | $(2,2)$ | $(4,4)$ | $(2,1)$ | $(4,0)$ | $(1,-1)$ | $(0,-1)$ |
| $\textit{rank}_4[i]$ | $4$ | $3$ | $6$ | $2$ | $5$ | $1$ | $0$ |

The ranks $\textit{rank}_2$ still repeat ($\mathtt{an}$ at positions $1$ and $3$, $\mathtt{na}$ at positions $2$ and $4$), but the ranks $\textit{rank}_4$ are all distinct. So $SA = [6, 5, 3, 1, 0, 4, 2]$ (rank $0$ corresponds to $i = 6$, rank $1$ to $i = 5$, etc.).

After $\lceil \log_2 n\rceil$ doublings, all ranks are distinct. If the pairs are sorted with radix sort (two counting sorts in a row -- first by the second element, then by the first; the ranks are small numbers), every step takes $O(n)$, and the total is $O(n \log n)$; with an ordinary sort, $O(n \log^2 n)$. There are also $O(n)$ algorithms: DC3 (*Juha Kärkkäinen, Peter Sanders*, 2003) and SA-IS (*Ge Nong, Sen Zhang, Wai Hong Chan*, 2009); SA-IS is also fast in practice.

**The LCP array in linear time** (T. Kasai et al., 2001): If every LCP value is computed separately by comparing adjacent suffixes from the beginning, $O(n^2)$ letter comparisons may be needed in total. Kasai's algorithm processes the suffixes in *text* order $T[0:], T[1:], \ldots$ and uses the following fact:

**Claim:** If the suffix $T[i:]$ and its predecessor in the suffix array share a prefix of length $h > 0$, then the suffix $T[i+1:]$ and its predecessor in the suffix array share a prefix of length at least $h - 1$.

**Proof:** Let $T[j:]$ be the predecessor of the suffix $T[i:]$. They start with the same letter, so after dropping it, $T[j+1:] < T[i+1:]$, and they share a prefix of length $h - 1$. The predecessor of the suffix $T[i+1:]$ in the suffix array is either $T[j+1:]$ or some suffix between them, and by the claim about the minimum over an interval, it shares at least $h - 1$ letters with $T[i+1:]$. $\square$

$\textsf{Kasai}(T, SA)$
1. **for** $r = 0$ **to** $n-1$: $\;\textit{rank}[SA[r]] = r$ $\quad$ *// the inverse suffix array*
2. $h = 0$
3. **for** $i = 0$ **to** $n-1$: $\quad$ *// suffixes in text order*
4. $\quad$ **if** $\textit{rank}[i] > 0$:
5. $\quad\quad j = SA[\textit{rank}[i] - 1]$ $\quad$ *// the previous suffix in the suffix array*
6. $\quad\quad$ **while** $T[i+h] = T[j+h]$: $\;h = h + 1$ $\quad$ *// the first $h$ letters are already known*
7. $\quad\quad LCP[\textit{rank}[i]] = h$
8. $\quad\quad$ **if** $h > 0$: $\;h = h - 1$
9. $\quad$ **else**: $\;h = 0$

The loop on line 6 stops at the latest when it reaches the unique $\mathtt{\\$}$. The variable $h$ never exceeds $n$, and in every step of the outer loop it decreases by at most $1$, so in total it is increased at most $2n$ times -- the time is $O(n)$.

**Example:** $T = \mathtt{banana\\$}$, $SA = [6, 5, 3, 1, 0, 4, 2]$, $\textit{rank} = [4, 3, 6, 2, 5, 1, 0]$.

| $i$ | $T[i:]$ | $\textit{rank}[i]$ | Predecessor $T[j:]$ | $h$ at start | $LCP[\textit{rank}[i]]$ |
| --- | --- | --- | --- | --- | --- |
| $0$ | $\mathtt{banana\\$}$ | $4$ | $\mathtt{anana\\$}$ ($j = 1$) | $0$ | $0$ |
| $1$ | $\mathtt{anana\\$}$ | $3$ | $\mathtt{ana\\$}$ ($j = 3$) | $0$ | $3$ |
| $2$ | $\mathtt{nana\\$}$ | $6$ | $\mathtt{na\\$}$ ($j = 4$) | $2$ | $2$ |
| $3$ | $\mathtt{ana\\$}$ | $2$ | $\mathtt{a\\$}$ ($j = 5$) | $1$ | $1$ |
| $4$ | $\mathtt{na\\$}$ | $5$ | $\mathtt{banana\\$}$ ($j = 0$) | $0$ | $0$ |
| $5$ | $\mathtt{a\\$}$ | $1$ | $\mathtt{\\$}$ ($j = 6$) | $0$ | $0$ |
| $6$ | $\mathtt{\\$}$ | $0$ | -- | -- | -- |

In row $i = 2$ the first $2$ letters are not compared: from $LCP = 3$ in the previous row we know that $\mathtt{nana\\$}$ and its predecessor share at least $\mathtt{na}$.

### Suffix Tree from the Suffix Array and the LCP Array

The leaves of a suffix tree, from left to right, are in suffix array order, and $LCP[r]$ is the letter depth of the node where the leaves $r-1$ and $r$ branch apart. Therefore the tree can be built by adding the leaves one at a time from left to right. A stack holds the *rightmost path* of the tree -- the path from the root to the last leaf added; for every node, its letter depth $\textit{depth}$ is known.

$\textsf{SA-to-SuffixTree}(T, SA, LCP)$
1. $S$ = a stack containing only the root ($\textit{depth} = 0$)
2. **for** $r = 0$ **to** $n-1$:
3. $\quad h = LCP[r]$ (if $r = 0$, then $h = 0$); $\;\textit{last} = \bot$
4. $\quad$ **while** $\textit{depth}(S.\textsf{top}) > h$: $\;\textit{last} = S.\textsf{pop}()$ $\quad$ *// go down the rightmost path to depth $h$*
5. $\quad$ **if** $\textit{depth}(S.\textsf{top}) < h$: $\quad$ *// the branching point is in the middle of the edge $S.\textsf{top} \to \textit{last}$*
6. $\quad\quad v$ = a new internal node with $\textit{depth} = h$; $\;v$ replaces $\textit{last}$ as a child of $S.\textsf{top}$, and $\textit{last}$ becomes a child of $v$
7. $\quad\quad S.\textsf{push}(v)$
8. $\quad$ a new leaf (the suffix $SA[r]$, $\textit{depth} = n - SA[r]$) becomes the last child of $S.\textsf{top}$; it is pushed onto the stack

The string of an edge is determined by the depths of its two ends: if the subtree of the node $u$ contains the leaf $SA[r]$, then the edge from $p$ to $u$ is $T[SA[r] + \textit{depth}(p) : SA[r] + \textit{depth}(u)]$. Every node is pushed onto and popped from the stack once, so the time is $O(n)$.

**Example:** $T = \mathtt{banana\\$}$, $SA = [6, 5, 3, 1, 0, 4, 2]$, $LCP = [-, 0, 1, 3, 0, 0, 2]$. Nodes are denoted by their strings, leaves by the suffix number.

| $r$ | Leaf | $h$ | Popped from the stack | New internal node | Stack after the step |
| --- | --- | --- | --- | --- | --- |
| $0$ | $6$ | $0$ | -- | -- | $\varepsilon, 6$ |
| $1$ | $5$ | $0$ | $6$ | -- | $\varepsilon, 5$ |
| $2$ | $3$ | $1$ | $5$ | $\mathtt{a}$ (children $5$, $3$) | $\varepsilon, \mathtt{a}, 3$ |
| $3$ | $1$ | $3$ | $3$ | $\mathtt{ana}$ (children $3$, $1$) | $\varepsilon, \mathtt{a}, \mathtt{ana}, 1$ |
| $4$ | $0$ | $0$ | $1, \mathtt{ana}, \mathtt{a}$ | -- | $\varepsilon, 0$ |
| $5$ | $4$ | $0$ | $0$ | -- | $\varepsilon, 4$ |
| $6$ | $2$ | $2$ | $4$ | $\mathtt{na}$ (children $4$, $2$) | $\varepsilon, \mathtt{na}, 2$ |

The result is the same tree as in the figure in the section "Suffix Trees". The internal nodes arise here exactly as in the **Cartesian tree** of the LCP array: the smallest LCP value in an interval is the depth of the node that splits this interval (equal values are merged into one node).

### LCA and RMQ in Constant Time

In several applications in this chapter we assumed that the answers to two kinds of queries can be found in $O(1)$ time:

* **LCA:** the lowest common ancestor of two tree nodes (the $\mathrm{lcp}$ of two suffixes in a suffix tree);
* **RMQ** (range minimum query): $\textsf{RMQ}_A(i, j)$ is the position of the smallest value in the interval $A[i..j]$ of the array $A$ (the $\mathrm{lcp}$ of two suffixes with the LCP array, document retrieval).

The two problems reduce to each other, and for both, after $O(n)$ preprocessing, $O(1)$ time per query is enough.

**Sparse table:** For every $i$ and every $k$ with $2^k \leq N$, precompute the minimum of the interval of length $2^k$ that starts at position $i$:

$$
M[k][i] = \min\left(A[i], \ldots, A[i + 2^k - 1]\right), \qquad M[k][i] = \min\left(M[k-1][i],\; M[k-1][i + 2^{k-1}]\right).
$$

The table has $O(N \log N)$ values, and each is computed in $O(1)$ time. For a query $[i, j]$, choose the largest $k$ with $2^k \leq j - i + 1$; two intervals of length $2^k$ -- one starting at position $i$, the other ending at position $j$ -- together cover all of $[i, j]$ (they may overlap, but that does not affect the minimum):

$$
\min\left(A[i..j]\right) = \min\left(M[k][i],\; M[k][j - 2^k + 1]\right), \qquad k = \lfloor \log_2 (j - i + 1) \rfloor.
$$

(In practice, the table stores the *position* of the minimum rather than its value.)

**Example:** $A = [3, 8, 6, 4, 2, 5, 9, 7]$.

| $i$ | $0$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ | $7$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $M[0][i] = A[i]$ | $3$ | $8$ | $6$ | $4$ | $2$ | $5$ | $9$ | $7$ |
| $M[1][i]$ (length $2$) | $3$ | $6$ | $4$ | $2$ | $2$ | $5$ | $7$ | |
| $M[2][i]$ (length $4$) | $3$ | $2$ | $2$ | $2$ | $2$ | | | |
| $M[3][i]$ (length $8$) | $2$ | | | | | | | |

The query $[1, 3]$: length $3$, $k = 1$, $\min(M[1][1], M[1][2]) = \min(6, 4) = 4$. The query $[0, 6]$: length $7$, $k = 2$, $\min(M[2][0], M[2][3]) = \min(3, 2) = 2$.

**LCA via RMQ (Euler tour):** Traverse the tree depth-first and write down a node every time we arrive at it -- both when entering it for the first time and when returning from each child. A tree with $N$ nodes is traversed in $2N - 1$ steps; the array $E$ holds the visited nodes, the array $D$ their depths (the number of edges to the root), and $\textit{first}[v]$ is the first position where the node $v$ occurs in $E$. Then

$$
\mathrm{LCA}(u, v) = E\left[\textsf{RMQ}_D(\textit{first}[u], \textit{first}[v])\right] \quad (\text{if } \textit{first}[u] \leq \textit{first}[v]).
$$

Justification: on the way from $u$ to $v$, the tour does not leave the subtree of $\mathrm{LCA}(u, v)$, but it passes through $\mathrm{LCA}(u, v)$ itself -- the shallowest node in this part of the tour.

**Example:** The suffix tree of the text $\mathtt{banana\\$}$ (figure in the section "Suffix Trees"); internal nodes are denoted by their strings ($\varepsilon$ is the root), leaves by the suffix numbers.

| Position | $0$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ | $7$ | $8$ | $9$ | $10$ | $11$ | $12$ | $13$ | $14$ | $15$ | $16$ | $17$ | $18$ | $19$ | $20$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $E$ | $\varepsilon$ | $6$ | $\varepsilon$ | $\mathtt{a}$ | $5$ | $\mathtt{a}$ | $\mathtt{ana}$ | $3$ | $\mathtt{ana}$ | $1$ | $\mathtt{ana}$ | $\mathtt{a}$ | $\varepsilon$ | $0$ | $\varepsilon$ | $\mathtt{na}$ | $4$ | $\mathtt{na}$ | $2$ | $\mathtt{na}$ | $\varepsilon$ |
| $D$ | $0$ | $1$ | $0$ | $1$ | $2$ | $1$ | $2$ | $3$ | $2$ | $3$ | $2$ | $1$ | $0$ | $1$ | $0$ | $1$ | $2$ | $1$ | $2$ | $1$ | $0$ |

$\mathrm{LCA}(5, 3)$: $\textit{first}[5] = 4$, $\textit{first}[3] = 7$; the minimum of $D[4..7] = (2, 1, 2, 3)$ is at position $5$, so the LCA is $\mathtt{a}$, and $\mathrm{lcp}(\mathtt{a\\$}, \mathtt{ana\\$}) = 1$ (the letter depth of the node $\mathtt{a}$). $\mathrm{LCA}(1, 4)$: the minimum of $D[9..16]$ is at position $12$ -- the root, and $\mathrm{lcp}(\mathtt{anana\\$}, \mathtt{na\\$}) = 0$.

**RMQ via LCA (Cartesian tree):** The root of the Cartesian tree of an array $A$ is the position of the minimum; the left subtree is the Cartesian tree of the part of the array to the left of the minimum, the right subtree -- of the part to the right. Then $\textsf{RMQ}_A(i, j) = \mathrm{LCA}(i, j)$ in the Cartesian tree, and the Cartesian tree can be built in $O(N)$ time with a stack (as in the previous subsection). So the two problems are equivalent.

**Preprocessing in $O(n)$ time** (*Michael Bender, Martin Farach-Colton*, 2000): The sparse table takes $O(N \log N)$ space. In the Euler tour array $D$, adjacent values differ by exactly $\pm 1$, and this is exploited:

1. Split $D$ into blocks of length $b = \frac{1}{2}\log_2 N$. The minima of the blocks form an array of length $N/b$; build a sparse table for it -- $O\left(\frac{N}{b} \log N\right) = O(N)$.
2. A query that spans several blocks is the minimum of three parts: the end of the first block, the whole blocks in between (sparse table) and the beginning of the last block.
3. Queries inside one block: within a block, the position of the minimum depends only on the sequence of $\pm 1$ steps, and there are $2^{b-1} \leq \sqrt{N}$ such sequences. For each of them, precompute the answers for all $O(b^2)$ intervals -- $O(\sqrt{N} \log^2 N) = o(N)$ in total.

So after $O(n)$ preprocessing, the LCA can be found in $O(1)$ time, and via the Cartesian tree, so can the RMQ for any array.

Suffix arrays are closely related to the Burrows–Wheeler transform (see [4. The Burrows–Wheeler Transform]({{ '/lectures/lossless_burrows_wheeler/' | relative_url }})).

### The FM-Index

A suffix array for a text of length $n$ takes $n$ integers, i.e. $4n$ or $8n$ bytes -- many times more than the text itself. The human genome has about $3 \cdot 10^9$ letters $\mathtt{A}, \mathtt{C}, \mathtt{G}, \mathtt{T}$, and its suffix array does not fit into the memory of an ordinary computer. Paolo Ferragina and Giovanni Manzini (2000) discovered that the Burrows–Wheeler transform plus a few small tables are enough for pattern searching. This data structure is called the *FM-index*.

**BWT from the suffix array:** The sorted cyclic rotations (lecture 4) correspond to the sorted suffixes, because $\mathtt{\\$}$ is the smallest symbol. Therefore the last column of the BWT consists of the letters located right *before* each suffix:

$$
L[r] = T[SA[r] - 1] \quad (\text{if } SA[r] = 0, \text{ then } L[r] = \mathtt{\$}).
$$

For the text $\mathtt{banana\\$}$:

| $r$ | $SA[r]$ | Suffix (the $F$ column is its first letter) | $L[r]$ |
| --- | --- | --- | --- |
| $0$ | $6$ | $\mathtt{\\$}$ | $\mathtt{a}$ |
| $1$ | $5$ | $\mathtt{a\\$}$ | $\mathtt{n}$ |
| $2$ | $3$ | $\mathtt{ana\\$}$ | $\mathtt{n}$ |
| $3$ | $1$ | $\mathtt{anana\\$}$ | $\mathtt{b}$ |
| $4$ | $0$ | $\mathtt{banana\\$}$ | $\mathtt{\\$}$ |
| $5$ | $4$ | $\mathtt{na\\$}$ | $\mathtt{a}$ |
| $6$ | $2$ | $\mathtt{nana\\$}$ | $\mathtt{a}$ |

So $L = \mathtt{annb\\$aa}$ (the same as BWT($\mathtt{BANANA\\$}$) = $\mathtt{ANNB\\$AA}$ in lecture 4).

**Two auxiliary tables:**

* $C[c]$ -- the number of letters in the text that are alphabetically smaller than $c$. The rows whose suffixes start with the letter $c$ occupy the interval of the suffix array from $C[c]$ (inclusive) to $C[c] + (\text{frequency of the letter } c)$ (exclusive). In the example, $C[\mathtt{\\$}] = 0$, $C[\mathtt{a}] = 1$, $C[\mathtt{b}] = 4$, $C[\mathtt{n}] = 5$.
* $\textit{Occ}(c, i)$ -- the number of occurrences of the letter $c$ in the prefix $L[0]\ldots{}L[i-1]$ of the string $L$ (in the first $i$ letters).

With these tables we can express the LF mapping of lecture 4: $\textit{LF}(r) = C[L[r]] + \textit{Occ}(L[r], r)$. It relies on the same fact as the inverse BWT: equal letters in column $L$ and in column $F$ appear in one and the same order.

**Backward search:** All suffixes that start with the pattern $P$ occupy one contiguous interval $[sp, ep)$ in the suffix array. This interval is found by reading the pattern *from the end*: if we know the interval of the suffixes that start with $P[j+1]\ldots{}P[m-1]$, then the rows in it whose $L$ letter is $c = P[j]$ are mapped by the LF mapping exactly to the suffixes that start with $cP[j+1]\ldots{}P[m-1]$. Moreover, they are mapped to a contiguous interval, which is determined by its endpoints alone.

$\textsf{BackwardSearch}(P)$
1. $sp = 0$; $\;ep = n$ $\quad$ *// initially -- all rows*
2. **for** $j = m-1$ **downto** $0$:
3. $\quad c = P[j]$
4. $\quad sp = C[c] + \textit{Occ}(c, sp)$
5. $\quad ep = C[c] + \textit{Occ}(c, ep)$
6. $\quad$ **if** $sp \geq ep$: **return** "not found"
7. **return** $[sp, ep)$ $\quad$ *// the number of occurrences is $ep - sp$*

**Example:** We search for $P = \mathtt{ana}$ in the text $\mathtt{banana\\$}$ ($L = \mathtt{annb\\$aa}$).

| Step | Letter $c$ | $sp = C[c] + \textit{Occ}(c, sp)$ | $ep = C[c] + \textit{Occ}(c, ep)$ | Suffixes in the interval |
| --- | --- | --- | --- | --- |
| start | | $0$ | $7$ | all |
| $j = 2$ | $\mathtt{a}$ | $1 + 0 = 1$ | $1 + 3 = 4$ | $\mathtt{a\\$}, \mathtt{ana\\$}, \mathtt{anana\\$}$ |
| $j = 1$ | $\mathtt{n}$ | $5 + 0 = 5$ | $5 + 2 = 7$ | $\mathtt{na\\$}, \mathtt{nana\\$}$ |
| $j = 0$ | $\mathtt{a}$ | $1 + 1 = 2$ | $1 + 3 = 4$ | $\mathtt{ana\\$}, \mathtt{anana\\$}$ |

The pattern $\mathtt{ana}$ occurs $ep - sp = 2$ times; the positions are $SA[2] = 3$ and $SA[3] = 1$.

**Time and memory:**

* Counting the occurrences takes $m$ steps, each with two $\textit{Occ}$ queries. If the $\textit{Occ}$ values are stored only at every $b$-th position (at checkpoints) and the rest is counted from $L$, a query takes $O(b)$ time; with bit operations it can be done in constant time.
* To find the *positions* of the occurrences, only every $s$-th element of the suffix array is stored; a missing $SA[r]$ is found by stepping back with LF steps until a stored element is met ($\leq s$ steps).
* The string $L$ itself compresses well (see lecture 4 -- move-to-front and entropy codes), so the FM-index can take *less* space than the original text and still lets us search for any pattern. Such data structures are called *compressed indexes*.

The FM-index is used by the DNA read aligners Bowtie and BWA: millions of short DNA fragments must be located in the human genome, and the whole genome index fits into a few gigabytes of memory.

### LZ77 with a Suffix Array

At every cursor position $i$, an LZ77 encoder (see [3. Lempel–Ziv Algorithms]({{ '/lectures/lossless_lempel_ziv/' | relative_url }})) solves a string searching problem: find the longest string that starts at position $i$ and has already occurred earlier in the text (starts at some position $j < i$; the match may overlap the part being encoded). Practical encoders do this with hash tables and a limited window. A suffix array lets us solve this problem for *all* positions together in linear time and without a window limit.

**Definition:** The *longest previous factor* (LPF) array is

$$
\textit{LPF}[i] = \max \left\lbrace \mathrm{lcp}(T[i:], T[j:]) \,:\, 0 \leq j < i \right\rbrace,
$$

where $\mathrm{lcp}$ is the length of the longest common prefix of two suffixes (if $i = 0$, then $\textit{LPF}[0] = 0$). The position $j$ where the maximum is reached is called the *source* $\textit{src}[i]$.

**Main idea:** The $\mathrm{lcp}$ of two suffixes is the minimum of the LCP values between their rows in the suffix array. Therefore, moving away from the row of the suffix $T[i:]$, the $\mathrm{lcp}$ can only decrease. Of all earlier suffixes ($j < i$), the longest common prefix belongs to one of the two *nearest* ones -- the nearest one above in the suffix array and the nearest one below:

* $\textit{PSV}(i)$ (*previous smaller value*) -- the nearest row above the row of the suffix $T[i:]$ with $SA[r] < i$;
* $\textit{NSV}(i)$ (*next smaller value*) -- the nearest row below the row of the suffix $T[i:]$ with $SA[r] < i$.

Then $\textit{LPF}[i] = \max\left(\mathrm{lcp}(T[i:], T[SA[\textit{PSV}(i)]:]),\; \mathrm{lcp}(T[i:], T[SA[\textit{NSV}(i)]:])\right)$, and the source is whichever of the two suffixes gives the larger value. All $\textit{PSV}$ and $\textit{NSV}$ values can be found in one pass over the suffix array with a stack (similarly to building a Cartesian tree), and the $\textit{LPF}$ array can also be computed in $O(n)$ time (*Maxime Crochemore, Lucian Ilie*, 2008).

**LZ77 encoding with LPF:** The encoder outputs the same triples $(d, \ell, x)$ as in lecture 3: the match starts $d$ positions before the cursor, its length is $\ell$, and $x$ is the symbol after the match.

$\textsf{LZ77-SA}(T)$ $\quad$ *// $T[0:n]$; the last symbol $T[n-1] = \mathtt{\\$}$ is needed only for the suffix array*
1. Build $SA$, $LCP$ and $\textit{LPF}$ (together with the source positions $\textit{src}[i]$)
2. $i = 0$ $\quad$ *// cursor position*
3. **while** $i < n-1$:
4. $\quad \ell = \min(\textit{LPF}[i],\; n-2-i)$ $\quad$ *// leave at least one letter $x$ (before the dollar)*
5. $\quad$ **if** $\ell = 0$: output $(0, 0, T[i])$
6. $\quad$ **else** output $(i - \textit{src}[i], \ell, T[i+\ell])$
7. $\quad i = i + \ell + 1$

**Comparison with lecture 3:** $\textsf{LZ77-SA}$ does the same as $\textsf{LZ77-Encode}(T, n, W, L)$ with an unlimited window and look-ahead buffer ($W = L = \infty$): the window is all of the already encoded text $T[0:i]$, the look-ahead buffer is all of the remaining text. The only differences are in notation:

* Here positions are numbered from $0$ (as in suffix arrays), in lecture 3 from $1$. The triples $(d, \ell, x)$ do not depend on the numbering, because $d$ is a distance, not a position.
* The dollar is not encoded: it is needed only for the suffix array.
* If several earlier positions give a match of the same length, $\textsf{LZ77-Encode}$ chooses the nearest one (the smallest $d$), while $\textsf{LZ77-SA}$ chooses the one found via $\textit{PSV}$ or $\textit{NSV}$. Therefore $d$ may differ, but $\ell$ and $x$ are the same.

**Example:** $T = \mathtt{abcabcabd\\$}$ ($n = 10$). The suffix array is $[9, 0, 3, 6, 1, 4, 7, 2, 5, 8]$.

| $i$ | Suffix | $\textit{PSV}$ source | $\textit{NSV}$ source | $\textit{LPF}[i]$ | $\textit{src}[i]$ |
| --- | --- | --- | --- | --- | --- |
| $0$ | $\mathtt{abcabcabd\\$}$ | -- | -- | $0$ | -- |
| $1$ | $\mathtt{bcabcabd\\$}$ | $0$ | -- | $0$ | -- |
| $2$ | $\mathtt{cabcabd\\$}$ | $1$ | -- | $0$ | -- |
| $3$ | $\mathtt{abcabd\\$}$ | $0$ | $1$ | $5$ | $0$ |
| $4$ | $\mathtt{bcabd\\$}$ | $1$ | $2$ | $4$ | $1$ |
| $5$ | $\mathtt{cabd\\$}$ | $2$ | -- | $3$ | $2$ |

(The "source" columns contain the position $SA[r]$ in the corresponding row $r$; the table shows only the positions needed for encoding.) For example, right above the suffix $T[3:] = \mathtt{abcabd\\$}$ in the suffix array is $T[0:] = \mathtt{abcabcabd\\$}$ ($0 < 3$, common prefix $\mathtt{abcab}$ of length $5$), so $\textit{LPF}[3] = 5$.

The encoder outputs $(0,0,\mathtt{a})$, $(0,0,\mathtt{b})$, $(0,0,\mathtt{c})$, and then at position $i = 3$ -- $(3, 5, \mathtt{d})$: $5$ letters $\mathtt{abcab}$ are copied from $3$ positions back (the match overlaps the part being encoded), and $\mathtt{d}$ is appended.

**Where it is used:** Practical compressors (gzip, zstd) limit the window and search with hash tables or binary trees, because that is faster and needs less memory. Suffix arrays are used when an *optimal* factorization or a very long window is needed, for example when compressing large collections of similar texts (genomes of many people, document version histories). The number of LZ77 phrases $z$ is a measure of the repetitiveness of a text. The LZ index is based on it, while the r-index is based on a similar measure -- the number of runs of equal letters $r$ in the BWT string $L$. Like the FM-index, both allow searching directly in the compressed text.

## Problems

A tool for searching patterns in a dictionary: [Pattern Match](https://www.litscape.com/word_tools/pattern_match.php).

**Problem 14.1 (Longest common substrings):** The longest common substring of the texts $T_1$ and $T_2$ is the longest string that occurs in both texts. Dynamic programming gives an $O(n_1 \cdot n_2)$-time algorithm, where $\lvert T_1\rvert  = n_1$ and $\lvert T_2\rvert  = n_2$. (See [an example of building the table](https://bit.ly/3rcGUev).)

<img
  alt="Dynamic programming table for the longest common substring"
  src="{{ '/lectures/strings_suffix_structures/figs/longest-common-substring-matrix.png' | relative_url }}"
  style="width: 100%; max-width: 480px; border:none; background-color:#FFFFFF;"
/>

*Dynamic programming table for the strings $\mathtt{ABCXYZAY}$ and $\mathtt{XYZABCB}$: a cell contains the length of the longest common suffix of the two prefixes. The largest value $4$ corresponds to the longest common substring $\mathtt{XYZA}$.*

Consider the strings $T_1 = \mathtt{banana\\$}_1$ and $T_2 = \mathtt{guanabana\\$}_2$. They are written over the following alphabet:

$$
\Sigma = \lbrace \mathtt{\$}_1, \mathtt{\$}_2, \mathtt{a}, \mathtt{b}, \mathtt{g}, \mathtt{n}, \mathtt{u} \rbrace.
$$

* **(A)** Draw the suffix tree of the text $\mathtt{banana\\$}_1$.
* **(B)** Add the suffixes of the text $\mathtt{guanabana\\$}_2$ to the existing tree. (You may also build the suffix tree of the text $\mathtt{banana\\$}_1\mathtt{guanabana\\$}_2$ directly.)
* **(C)** Determine visually the longest common substring of the strings $\mathtt{banana}$ and $\mathtt{guanabana}$. Mark the corresponding node in the suffix tree. What property does the subtree of this node have?
* **(D)** Describe how to find this node with a single traversal of the tree, and justify that the whole algorithm takes $O(n_1+n_2)$ time. How can it be generalized to $k$ texts?

*Note:* Draw the suffix trees in compressed form; in the leaves, the text after the first dollar may be omitted.

**Solution:**

* **(A)** See the suffix tree of the text $\mathtt{banana\\$}$ in the section "Suffix Trees" (write $\mathtt{\\$}_1$ instead of $\mathtt{\\$}$).
* **(B)** The figure shows the generalized suffix tree (the leaves are colored by text; the squares contain the starting position of the suffix in its own text).

<img
  alt="Generalized suffix tree for the texts banana and guanabana"
  src="{{ '/lectures/strings_suffix_structures/figs/banana-guanabana-suffix-tree.svg' | relative_url }}"
  style="width: 100%; max-width: 830px; border:none; background-color:#FFFFFF;"
/>

* **(C)** The longest common substring is $\mathtt{bana}$ (shown in blue in the figure). The subtree of the node $\mathtt{bana}$ contains both a leaf from $\mathtt{banana\\$}_1$ and a leaf from $\mathtt{guanabana\\$}_2$, and among all nodes with this property it has the largest letter depth ($4$). (The node $\mathtt{ana}$ also has leaves of both texts, but its letter depth is $3$.)
* **(D)** Traversing the tree depth-first (DFS), compute two bits for every node from its children: whether the subtree contains a $\mathtt{\\$}_1$ leaf and whether it contains a $\mathtt{\\$}_2$ leaf; at the same time compute the letter depth (the parent's depth plus the length of the edge). Among the nodes with both bits set, choose the deepest. Every node is processed once, and the number of nodes is $O(n_1 + n_2)$. For texts $T_1, \ldots, T_k$, store a vector of $k$ bits instead of a pair of bits; a node qualifies if it has all $k$ bits (or at least $m$ bits, if we look for a substring that occurs in at least $m$ texts).

**Problem 14.2 (Building a suffix array):** Consider the text $\mathtt{mississippi\\$}$ over the alphabet $\Sigma = \lbrace \mathtt{\\$}, \mathtt{i}, \mathtt{m}, \mathtt{p}, \mathtt{s} \rbrace$ (the symbols are listed in alphabetical order).

* **(A)** Build the suffix array of this text.
* **(B)** Build the LCP array -- find the longest common prefixes of every two alphabetically adjacent suffixes.
* **(C)** Use the suffix array and the LCP array to build the (compressed) suffix tree of this text.

**Solution:**

```python
T = 'mississippi$'
SA = sorted(range(len(T)), key=lambda i: T[i:])
for r, i in enumerate(SA):
    print(r, i, T[i:])
```

| $r$ | $SA[r]$ | Suffix | $LCP[r]$ |
| --- | --- | --- | --- |
| $0$ | $11$ | $\mathtt{\\$}$ | -- |
| $1$ | $10$ | $\mathtt{i\\$}$ | $0$ |
| $2$ | $7$ | $\mathtt{ippi\\$}$ | $1$ |
| $3$ | $4$ | $\mathtt{issippi\\$}$ | $1$ |
| $4$ | $1$ | $\mathtt{ississippi\\$}$ | $4$ |
| $5$ | $0$ | $\mathtt{mississippi\\$}$ | $0$ |
| $6$ | $9$ | $\mathtt{pi\\$}$ | $0$ |
| $7$ | $8$ | $\mathtt{ppi\\$}$ | $1$ |
| $8$ | $6$ | $\mathtt{sippi\\$}$ | $0$ |
| $9$ | $3$ | $\mathtt{sissippi\\$}$ | $2$ |
| $10$ | $5$ | $\mathtt{ssippi\\$}$ | $1$ |
| $11$ | $2$ | $\mathtt{ssissippi\\$}$ | $3$ |

* **(A)** $SA = [11, 10, 7, 4, 1, 0, 9, 8, 6, 3, 5, 2]$.
* **(B)** $LCP = [-, 0, 1, 1, 4, 0, 0, 1, 0, 2, 1, 3]$.
* **(C)** The tree is built from left to right: the leaves are in suffix array order, and every value $LCP[r]$ is the letter depth of the node where the leaves $r-1$ and $r$ branch apart. For example, $LCP[4] = 4$ means that $\mathtt{issippi\\$}$ and $\mathtt{ississippi\\$}$ branch apart at the node $\mathtt{issi}$; $LCP[2] = LCP[3] = 1$ means that the leaves $1$, $2$ and the node $\mathtt{issi}$ are children of the node $\mathtt{i}$; $LCP[r] = 0$ means that the leaf $r$ starts a new subtree of the root. This is exactly how the algorithm $\textsf{SA-to-SuffixTree}$ works (section "Suffix Tree from the Suffix Array and the LCP Array").

<img
  alt="Suffix tree, suffix array and LCP array of the text mississippi$"
  src="{{ '/lectures/strings_suffix_structures/figs/mississippi-suffix-tree.svg' | relative_url }}"
  style="width: 100%; max-width: 730px; border:none; background-color:#FFFFFF;"
/>

**Problem 14.3 (Prefix doubling and Kasai's algorithm):** Consider the text $T = \mathtt{ababaa\\$}$ over the alphabet $\mathtt{\\$} < \mathtt{a} < \mathtt{b}$.

* **(A)** Use prefix doubling to find the ranks $\textit{rank}_1$, $\textit{rank}_2$, $\textit{rank}_4$ and the suffix array. How many doubling steps are needed?
* **(B)** Use Kasai's algorithm to find the LCP array. For every $i$, give the predecessor of the suffix $T[i:]$ in the suffix array and the value of $h$ with which the comparison starts.
* **(C)** Justify why, for the text $\mathtt{a}^{n-1}\mathtt{\\$}$, naive suffix sorting needs $\Theta(n^2 \log n)$ letter comparisons (if the sort makes $\Theta(n \log n)$ comparisons), while prefix doubling needs only $O(n \log n)$ time.

**Solution:**

* **(A)** Letter ranks: $\mathtt{\\$} = 0$, $\mathtt{a} = 1$, $\mathtt{b} = 2$.

  | $i$ | $0$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | $T[i]$ | $\mathtt{a}$ | $\mathtt{b}$ | $\mathtt{a}$ | $\mathtt{b}$ | $\mathtt{a}$ | $\mathtt{a}$ | $\mathtt{\\$}$ |
  | $\textit{rank}_1[i]$ | $1$ | $2$ | $1$ | $2$ | $1$ | $1$ | $0$ |
  | pair $(\textit{rank}_1[i], \textit{rank}_1[i+1])$ | $(1,2)$ | $(2,1)$ | $(1,2)$ | $(2,1)$ | $(1,1)$ | $(1,0)$ | $(0,-1)$ |
  | $\textit{rank}_2[i]$ | $3$ | $4$ | $3$ | $4$ | $2$ | $1$ | $0$ |
  | pair $(\textit{rank}_2[i], \textit{rank}_2[i+2])$ | $(3,3)$ | $(4,4)$ | $(3,2)$ | $(4,1)$ | $(2,0)$ | $(1,-1)$ | $(0,-1)$ |
  | $\textit{rank}_4[i]$ | $4$ | $6$ | $3$ | $5$ | $2$ | $1$ | $0$ |

  After the first doubling, the ranks still repeat ($\mathtt{ab}$ at positions $0$ and $2$, $\mathtt{ba}$ at positions $1$ and $3$); after the second, all are distinct. $2$ doubling steps are needed, and $SA = [6, 5, 4, 2, 0, 3, 1]$ (the suffixes $\mathtt{\\$}$, $\mathtt{a\\$}$, $\mathtt{aa\\$}$, $\mathtt{abaa\\$}$, $\mathtt{ababaa\\$}$, $\mathtt{baa\\$}$, $\mathtt{babaa\\$}$).
* **(B)** $\textit{rank} = [4, 6, 3, 5, 2, 1, 0]$.

  | $i$ | $T[i:]$ | Predecessor $T[j:]$ | $h$ at start | $LCP[\textit{rank}[i]]$ |
  | --- | --- | --- | --- | --- |
  | $0$ | $\mathtt{ababaa\\$}$ | $\mathtt{abaa\\$}$ ($j = 2$) | $0$ | $LCP[4] = 3$ |
  | $1$ | $\mathtt{babaa\\$}$ | $\mathtt{baa\\$}$ ($j = 3$) | $2$ | $LCP[6] = 2$ |
  | $2$ | $\mathtt{abaa\\$}$ | $\mathtt{aa\\$}$ ($j = 4$) | $1$ | $LCP[3] = 1$ |
  | $3$ | $\mathtt{baa\\$}$ | $\mathtt{ababaa\\$}$ ($j = 0$) | $0$ | $LCP[5] = 0$ |
  | $4$ | $\mathtt{aa\\$}$ | $\mathtt{a\\$}$ ($j = 5$) | $0$ | $LCP[2] = 1$ |
  | $5$ | $\mathtt{a\\$}$ | $\mathtt{\\$}$ ($j = 6$) | $0$ | $LCP[1] = 0$ |
  | $6$ | $\mathtt{\\$}$ | -- | -- | -- |

  $LCP = [-, 0, 1, 1, 3, 0, 2]$. In the rows $i = 1$ and $i = 2$, the comparison does not start from the beginning but from $h = 2$ and $h = 1$.
* **(C)** Comparing the suffixes $\mathtt{a}^k\mathtt{\\$}$ and $\mathtt{a}^l\mathtt{\\$}$ takes $\min(k, l) + 1$ letter comparisons, and for most pairs this is $\Theta(n)$; so $\Theta(n \log n)$ suffix comparisons need $\Theta(n^2 \log n)$ letter comparisons. Prefix doubling does not compare letters but pairs of ranks ($O(1)$ per pair), and it needs $\lceil \log_2 n \rceil$ steps of $O(n)$ each (with radix sort), no matter how long the repeated parts are.

**Problem 14.4 (Searching in a suffix array):** Use the suffix array of the text $\mathtt{mississippi\\$}$ from Problem 14.2.

* **(A)** Use $\textsf{SA-Search}$ to find the interval $[sp, ep)$ for the pattern $P = \mathtt{ssi}$. For every step, write down $[lo, hi)$, $\textit{mid}$ and the suffix being compared. At which positions does $P$ occur in the text?
* **(B)** Do the same for the pattern $P = \mathtt{ppa}$. How does the result show that the pattern does not occur? Between which suffixes would it be in the suffix array?
* **(C)** How many letter comparisons does $\textsf{SA-Search}$ need in the worst case for a text of length $n$ and a pattern of length $m$?

**Solution:**

* **(A)**

  | Search | $[lo, hi)$ | $\textit{mid}$ | $T[SA[\textit{mid}]:]$ | Comparison with $\mathtt{ssi}$ |
  | --- | --- | --- | --- | --- |
  | $sp$ | $[0, 12)$ | $6$ | $\mathtt{pi\\$}$ | $\mathtt{pi\\$} < \mathtt{ssi}$, so $lo = 7$ |
  | $sp$ | $[7, 12)$ | $9$ | $\mathtt{sissippi\\$}$ | $\mathtt{sis} < \mathtt{ssi}$, so $lo = 10$ |
  | $sp$ | $[10, 12)$ | $11$ | $\mathtt{ssissippi\\$}$ | $\mathtt{ssi} \geq \mathtt{ssi}$, so $hi = 11$ |
  | $sp$ | $[10, 11)$ | $10$ | $\mathtt{ssippi\\$}$ | $\mathtt{ssi} \geq \mathtt{ssi}$, so $hi = 10$; $\;sp = 10$ |
  | $ep$ | $[10, 12)$ | $11$ | $\mathtt{ssissippi\\$}$ | $\mathtt{ssi} \leq \mathtt{ssi}$, so $lo = 12$; $\;ep = 12$ |

  The interval is $[10, 12)$: $\mathtt{ssi}$ occurs $2$ times, at positions $SA[10] = 5$ and $SA[11] = 2$ ($\mathtt{mi\underline{ssi}ssippi}$, $\mathtt{missi\underline{ssi}ppi}$).
* **(B)**

  | Search | $[lo, hi)$ | $\textit{mid}$ | $T[SA[\textit{mid}]:]$ | Comparison with $\mathtt{ppa}$ |
  | --- | --- | --- | --- | --- |
  | $sp$ | $[0, 12)$ | $6$ | $\mathtt{pi\\$}$ | $\mathtt{pi\\$} < \mathtt{ppa}$, so $lo = 7$ |
  | $sp$ | $[7, 12)$ | $9$ | $\mathtt{sissippi\\$}$ | $\mathtt{sis} \geq \mathtt{ppa}$, so $hi = 9$ |
  | $sp$ | $[7, 9)$ | $8$ | $\mathtt{sippi\\$}$ | $\mathtt{sip} \geq \mathtt{ppa}$, so $hi = 8$ |
  | $sp$ | $[7, 8)$ | $7$ | $\mathtt{ppi\\$}$ | $\mathtt{ppi} \geq \mathtt{ppa}$, so $hi = 7$; $\;sp = 7$ |
  | $ep$ | $[7, 12)$ | $9$ | $\mathtt{sissippi\\$}$ | $\mathtt{sis} > \mathtt{ppa}$, so $hi = 9$ |
  | $ep$ | $[7, 9)$ | $8$ | $\mathtt{sippi\\$}$ | $\mathtt{sip} > \mathtt{ppa}$, so $hi = 8$ |
  | $ep$ | $[7, 8)$ | $7$ | $\mathtt{ppi\\$}$ | $\mathtt{ppi} > \mathtt{ppa}$, so $hi = 7$; $\;ep = 7$ |

  $sp = ep = 7$, so the interval is empty and the pattern does not occur. In the suffix array, $\mathtt{ppa}$ would be between rows $6$ ($\mathtt{pi\\$}$) and $7$ ($\mathtt{ppi\\$}$).
* **(C)** Each binary search makes $\lceil \log_2 (n+1) \rceil$ steps, each with at most $m$ letter comparisons. In total $O(m \log n)$; here at most $2 \cdot 4 \cdot 3 = 24$ letter comparisons.

**Problem 14.5 (The Burrows–Wheeler transform):** Consider the text $T = \mathtt{ananas\\$}$ over the alphabet $\mathtt{\\$} < \mathtt{a} < \mathtt{n} < \mathtt{s}$.

* **(A)** Write out all cyclic rotations of the text $T$, sort them alphabetically and find the BWT -- the last column $L$ of the sorted matrix. In which row is $T$ itself?
* **(B)** Find the suffix array and check that $L[r] = T[SA[r]-1]$.
* **(C)** Recover the text $T$ from $L$ with the LF mapping $\textit{LF}(r) = C[L[r]] + \textit{Occ}(L[r], r)$.

**Solution:**

* **(A)** The cyclic rotations are $\mathtt{ananas\\$}$, $\mathtt{nanas\\$a}$, $\mathtt{anas\\$an}$, $\mathtt{nas\\$ana}$, $\mathtt{as\\$anan}$, $\mathtt{s\\$anana}$, $\mathtt{\\$ananas}$. Sorted:

  | $r$ | Cyclic rotation | $F[r]$ | $L[r]$ |
  | --- | --- | --- | --- |
  | $0$ | $\mathtt{\\$ananas}$ | $\mathtt{\\$}$ | $\mathtt{s}$ |
  | $1$ | $\mathtt{ananas\\$}$ | $\mathtt{a}$ | $\mathtt{\\$}$ |
  | $2$ | $\mathtt{anas\\$an}$ | $\mathtt{a}$ | $\mathtt{n}$ |
  | $3$ | $\mathtt{as\\$anan}$ | $\mathtt{a}$ | $\mathtt{n}$ |
  | $4$ | $\mathtt{nanas\\$a}$ | $\mathtt{n}$ | $\mathtt{a}$ |
  | $5$ | $\mathtt{nas\\$ana}$ | $\mathtt{n}$ | $\mathtt{a}$ |
  | $6$ | $\mathtt{s\\$anana}$ | $\mathtt{s}$ | $\mathtt{a}$ |

  BWT($\mathtt{ananas\\$}$) $= \mathtt{s\\$nnaaa}$; the text itself is in row $1$ (the row where $L[r] = \mathtt{\\$}$). Equal letters cluster together in the $L$ column ($\mathtt{nn}$, $\mathtt{aaa}$), because they are followed by similar contexts: every $\mathtt{n}$ is followed by $\mathtt{a}$, and every $\mathtt{a}$ by $\mathtt{n}$ or $\mathtt{s}$.
* **(B)** The sorted suffixes are $\mathtt{\\$}$ (6), $\mathtt{ananas\\$}$ (0), $\mathtt{anas\\$}$ (2), $\mathtt{as\\$}$ (4), $\mathtt{nanas\\$}$ (1), $\mathtt{nas\\$}$ (3), $\mathtt{s\\$}$ (5), so $SA = [6, 0, 2, 4, 1, 3, 5]$. The letters before the suffixes: $T[5] = \mathtt{s}$, $\mathtt{\\$}$ (because $SA[1] = 0$), $T[1] = \mathtt{n}$, $T[3] = \mathtt{n}$, $T[0] = \mathtt{a}$, $T[2] = \mathtt{a}$, $T[4] = \mathtt{a}$ -- this is the same $L = \mathtt{s\\$nnaaa}$.
* **(C)** The column $F$ is the letters of $L$ sorted: $\mathtt{\\$aaanns}$, so $C[\mathtt{\\$}] = 0$, $C[\mathtt{a}] = 1$, $C[\mathtt{n}] = 4$, $C[\mathtt{s}] = 6$. The LF mapping:

  | $r$ | $0$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | $L[r]$ | $\mathtt{s}$ | $\mathtt{\\$}$ | $\mathtt{n}$ | $\mathtt{n}$ | $\mathtt{a}$ | $\mathtt{a}$ | $\mathtt{a}$ |
  | $\textit{LF}(r)$ | $6+0=6$ | $0+0=0$ | $4+0=4$ | $4+1=5$ | $1+0=1$ | $1+1=2$ | $1+2=3$ |

  Row $0$ holds the rotation that starts with $\mathtt{\\$}$, so $L[0]$ is the last letter of the text. From it, LF steps take us backward through the text: the rows $0 \to 6 \to 3 \to 5 \to 2 \to 4 \to 1$, whose $L$ letters are $\mathtt{s}, \mathtt{a}, \mathtt{n}, \mathtt{a}, \mathtt{n}, \mathtt{a}, \mathtt{\\$}$. Reading them from the end gives $\mathtt{ananas}$ (and we stop at row $1$, which holds $\mathtt{\\$}$).

**Problem 14.6 (Searching with the FM-index):** Consider the text $T = \mathtt{abaaba\\$}$ over the alphabet $\Sigma = \lbrace \mathtt{\\$}, \mathtt{a}, \mathtt{b} \rbrace$.

* **(A)** Find the suffix array and the BWT string $L$ (use $L[r] = T[SA[r]-1]$).
* **(B)** Find the table $C[c]$.
* **(C)** Use backward search to determine how many times $\mathtt{aba}$ occurs in the text and at which positions.
* **(D)** Use backward search to confirm that $\mathtt{bb}$ does not occur in the text.

**Solution:**

* **(A)** The sorted suffixes: $\mathtt{\\$}$ (6), $\mathtt{a\\$}$ (5), $\mathtt{aaba\\$}$ (2), $\mathtt{aba\\$}$ (3), $\mathtt{abaaba\\$}$ (0), $\mathtt{ba\\$}$ (4), $\mathtt{baaba\\$}$ (1). So $SA = [6, 5, 2, 3, 0, 4, 1]$ and $L = \mathtt{abba\\$aa}$.
* **(B)** The text has one $\mathtt{\\$}$, four $\mathtt{a}$ and two $\mathtt{b}$, so $C[\mathtt{\\$}] = 0$, $C[\mathtt{a}] = 1$, $C[\mathtt{b}] = 5$.
* **(C)** Start: $[0, 7)$. Letter $\mathtt{a}$: $sp = 1 + \textit{Occ}(\mathtt{a}, 0) = 1$, $ep = 1 + \textit{Occ}(\mathtt{a}, 7) = 1 + 4 = 5$. Letter $\mathtt{b}$: $sp = 5 + \textit{Occ}(\mathtt{b}, 1) = 5$, $ep = 5 + \textit{Occ}(\mathtt{b}, 5) = 5 + 2 = 7$. Letter $\mathtt{a}$: $sp = 1 + \textit{Occ}(\mathtt{a}, 5) = 1 + 2 = 3$, $ep = 1 + \textit{Occ}(\mathtt{a}, 7) = 5$. The interval $[3, 5)$: $\mathtt{aba}$ occurs $2$ times, at positions $SA[3] = 3$ and $SA[4] = 0$.
* **(D)** Letter $\mathtt{b}$: $[5, 7)$ (as before). The next letter $\mathtt{b}$: $sp = 5 + \textit{Occ}(\mathtt{b}, 5) = 7$, $ep = 5 + \textit{Occ}(\mathtt{b}, 7) = 7$. Since $sp \geq ep$, the pattern does not occur. (In rows $5$ and $6$, whose suffixes start with $\mathtt{b}$, the $L$ letters are $\mathtt{a}$ -- no $\mathtt{b}$ is preceded by $\mathtt{b}$.)

**Problem 14.7 (LZ77 with the longest previous factor):** Consider the text $T = \mathtt{abababb\\$}$ ($n = 8$; the dollar is needed only for the suffix array).

* **(A)** Find the suffix array and the LCP array.
* **(B)** Use $\textit{PSV}$ and $\textit{NSV}$ to find $\textit{LPF}[2]$ and its source position $\textit{src}[2]$.
* **(C)** Find the LZ77 triples $(d, \ell, x)$ output by $\textsf{LZ77-SA}$. Write the encoding as a table, as in Problem 3.1 of lecture 3 (cursor, window, longest match, output).
* **(D)** Decode the triples with $\textsf{LZ77-Decode}$, and also write them in the *gzip* format of Problem 3.1 (a letter $x$ as $(1, x)$, a match of length at least $3$ as $(0, d, \ell)$).

**Solution:**

* **(A)** The sorted suffixes and the LCP with the previous suffix:

  | $r$ | $0$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ | $7$ |
  | --- | --- | --- | --- | --- | --- | --- | --- | --- |
  | $SA[r]$ | $7$ | $0$ | $2$ | $4$ | $6$ | $1$ | $3$ | $5$ |
  | Suffix | $\mathtt{\\$}$ | $\mathtt{abababb\\$}$ | $\mathtt{ababb\\$}$ | $\mathtt{abb\\$}$ | $\mathtt{b\\$}$ | $\mathtt{bababb\\$}$ | $\mathtt{babb\\$}$ | $\mathtt{bb\\$}$ |
  | $LCP[r]$ | -- | $0$ | $4$ | $2$ | $0$ | $1$ | $3$ | $1$ |

* **(B)** The suffix $T[2:] = \mathtt{ababb\\$}$ is in row $2$. The nearest row above it with $SA[r] < 2$ is row $1$ ($SA[1] = 0$), $\mathrm{lcp} = LCP[2] = 4$. The nearest row below it with $SA[r] < 2$ is row $5$ ($SA[5] = 1$), $\mathrm{lcp} = \min(LCP[3], LCP[4], LCP[5]) = \min(2, 0, 1) = 0$. So $\textit{LPF}[2] = 4$ and $\textit{src}[2] = 0$: the string $\mathtt{abab}$ that starts at position $2$ has already started at position $0$.
* **(C)** The cursor $i$ splits the text into two parts: the window $T[0:i]$ is the already encoded text (the window is unlimited), the look-ahead buffer $T[i:n-1]$ is the not yet encoded text (without the dollar). The longest match starts in the window at position $\textit{src}[i]$, so $d = i - \textit{src}[i]$, and $\ell = \min(\textit{LPF}[i], n-2-i)$.

  | Cursor $i$ | Window | Look-ahead buffer | Longest match | Output |
  | --- | --- | --- | --- | --- |
  | $0$ | -- | $\mathtt{abababb}$ | none ($\textit{LPF}[0] = 0$) | $(0, 0, \mathtt{a})$ |
  | $1$ | $\mathtt{a}$ | $\mathtt{bababb}$ | none ($\textit{LPF}[1] = 0$) | $(0, 0, \mathtt{b})$ |
  | $2$ | $\mathtt{ab}$ | $\mathtt{ababb}$ | $\mathtt{abab}$ from position $0$: $d = 2$, $\ell = \min(4, 8-2-2) = 4$ | $(2, 4, \mathtt{b})$ |

  Then $i = 2 + 4 + 1 = 7 = n - 1$, and the encoding ends. The match $\mathtt{abab}$ starts in the window but continues into the look-ahead buffer: $d = 2 < \ell = 4$. In the numbering of lecture 3 (from $1$), the cursor would be at positions $1, 2, 3$, but the triples are the same. $\textsf{LZ77-Encode}$ with $W = L = \infty$ also outputs exactly these triples.
* **(D)** The decoder does not search for anything, it only copies one letter at a time:

  | Triple | What the decoder does | Decoded text |
  | --- | --- | --- |
  | $(0, 0, \mathtt{a})$ | writes $\mathtt{a}$ | $\mathtt{a}$ |
  | $(0, 0, \mathtt{b})$ | writes $\mathtt{b}$ | $\mathtt{ab}$ |
  | $(2, 4, \mathtt{b})$ | $T[2] = T[0]$, $T[3] = T[1]$, $T[4] = T[2]$, $T[5] = T[3]$, writes $\mathtt{b}$ | $\mathtt{abababb}$ |

  The letters $T[4]$ and $T[5]$ are copied from positions that were decoded during this same triple -- that is why they are copied one at a time. In the *gzip* format, the symbol after a match is not output, so the last $\mathtt{b}$ is output as a separate letter: $(1,\mathtt{a}), (1,\mathtt{b}), (0,2,4), (1,\mathtt{b})$.

## References

* [MIT 6.851 Advanced Data Structures: Session 16 -- Strings](https://ocw.mit.edu/courses/electrical-engineering-and-computer-science/6-851-advanced-data-structures-spring-2012/lecture-videos/session-16-strings/)
* [Suffix tries (video)](https://youtu.be/hLsrPsFHPcQ)
* [CMU: Suffix Trees (slides)](https://www.cs.cmu.edu/~ckingsf/bioinfo-lectures/suffixtrees.pdf)
* [Suffix Arrays (Yale, J. Aspnes)](https://www.cs.yale.edu/homes/aspnes/pinewiki/SuffixArrays.html) -- on suffix arrays and the Burrows–Wheeler transform.
* [Suffix arrays: additional explanations (arXiv:1311.1762)](https://arxiv.org/pdf/1311.1762.pdf)
* E.Ukkonen. [On-line construction of suffix trees](https://doi.org/10.1007/BF01206331). *Algorithmica* 14(3), 1995.
* S.Muthukrishnan. Efficient algorithms for document retrieval problems. *SODA 2002*, 657--666.
* P.Ferragina, G.Manzini. [Opportunistic data structures with applications](https://doi.org/10.1109/SFCS.2000.892127). *FOCS 2000* -- the original FM-index paper.
* M.Crochemore, L.Ilie. [Computing Longest Previous Factor in linear time and applications](https://doi.org/10.1016/j.ipl.2007.10.006). *Information Processing Letters* 106(2), 2008.
* [MIT 6.854J Advanced Algorithms (1999)](https://dspace.mit.edu/bitstream/handle/1721.1/36897/6-854JFall-1999/OcwWeb/Electrical-Engineering-and-Computer-Science/6-854JAdvanced-AlgorithmsFall1999/CourseHome/index.htm)
