"""Verify the constructions in the accompanying note, using Python 3.9+.

Run 'python3 multipoles.py'. With --table, print explicit cycle-edge
colourings, one for each input up to a simultaneous colour permutation.
The lower bound is a mathematical argument, not checked by this program.
"""
from itertools import product
import sys

COLORS = (1, 2, 3)


def rim(n):
    return tuple((v, (v + 1) % n) for v in range(n))


# A graph is (number of vertices, internal edges, ordered terminal vertices).
STEP = (10, rim(10) + ((0, 6), (3, 8)), (2, 5, 7, 9, 1, 4))
BASE3 = (1, (), (0, 0, 0))
BASE4 = (8, rim(8) + ((0, 4), (2, 5)), (1, 3, 6, 7))


def extend(graph):
    """Join the last two terminals of graph to vertices 1 and 4 of STEP."""
    n, edges, ports = graph
    k, extra, new = STEP
    join = tuple((a, n + b) for a, b in zip(ports[-2:], new[-2:]))
    extra = tuple((n + a, n + b) for a, b in extra)
    return n + k, edges + extra + join, ports[:-2] + tuple(n + a for a in new[:-2])


def check_shape(graph):
    n, edges, ports = graph
    degrees = [0] * n
    for a, b in edges:
        if not (0 <= a < n and 0 <= b < n and a != b):
            raise ValueError("invalid internal edge")
        degrees[a] += 1
        degrees[b] += 1
    for v in ports:
        if not 0 <= v < n:
            raise ValueError("invalid terminal")
        degrees[v] += 1
    if degrees != [3] * n:
        raise ValueError("not cubic")


def colour(graph, fixed):
    """Backtrack over edge colours. Unspecified terminals are free variables."""
    n, edges, ports = graph
    used = [set() for _ in range(n)]
    todo = list(edges) + [(v,) for v in ports[len(fixed):]]
    values = [0] * len(todo)
    for v, c in zip(ports, fixed):
        if c in used[v]:
            return None
        used[v].add(c)

    def search(left):
        if not left:
            return tuple(values)
        best = 4
        for i in left:
            options = [c for c in COLORS if all(c not in used[v] for v in todo[i])]
            if not options:
                return None
            if len(options) < best:
                best, chosen, choices = len(options), i, options
        rest = [i for i in left if i != chosen]
        for c in choices:
            values[chosen] = c
            for v in todo[chosen]:
                used[v].add(c)
            result = search(rest)
            if result is not None:
                return result
            for v in todo[chosen]:
                used[v].remove(c)
        return None

    return search(list(range(len(todo))))


def verify_word(graph, word, witness):
    """Independently check the returned assignment vertex by vertex."""
    n, edges, ports = graph
    if witness is None or len(witness) != len(edges) + len(ports) - len(word):
        raise ValueError(f"missing extension for {word}")
    incident = [[] for _ in range(n)]
    for (a, b), c in zip(edges, witness):
        incident[a].append(c)
        incident[b].append(c)
    for v, c in zip(ports, word + witness[len(edges):]):
        incident[v].append(c)
    if any(tuple(sorted(row)) != COLORS for row in incident):
        raise ValueError(f"bad extension for {word}")


def parity(word):
    return all(word.count(c) % 2 == len(word) % 2 for c in COLORS)


def canonical(word):
    labels = list(dict.fromkeys(word))
    return tuple(labels.index(c) + 1 for c in word)


def digits(word):
    return ''.join(map(str, word))


def main():
    examples = (BASE3, BASE4, extend(BASE3), extend(BASE4), extend(extend(BASE3)))
    for graph in (STEP,) + examples:
        check_shape(graph)
    if '--table' in sys.argv:
        print('input  rim(01,12,...,90)  chords(06,38)  outputs(1,4)')
    for word in product(COLORS, repeat=4):
        w = colour(STEP, word)
        verify_word(STEP, word, w)
        if '--table' in sys.argv and canonical(word) == word:
            print(f'{digits(word)}   {digits(w[:10])}        {digits(w[10:12])}             {digits(w[12:])}')
    print("10-vertex step: 81/81 unrestricted four-terminal assignments extend.")
    count = sum(colour(STEP, word) is not None for word in product(COLORS, repeat=6))
    if count != 99:
        raise ValueError(f"unexpected number of labelled words: {count}")
    print("Step alone: 99/183 parity-admissible six-terminal words extend.")
    for graph in examples:
        n, _, ports = graph
        total = 0
        for word in product(COLORS, repeat=len(ports)):
            if parity(word):
                verify_word(graph, word, colour(graph, word))
                total += 1
        print(f'm={len(ports)}, n={n}: all {total} parity-admissible words extend.')


if __name__ == "__main__":
    main()
