"""Finite checks for the boundary-state bound. Python 3.10+, standard library.

A word records named colours in terminal order. A state is represented by
the word obtained by renaming the colours in order of first occurrence.
Terminal permutations act on sets of states, never on individual states
when counting them.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb

COLOURS = (1, 2, 3)


def lower(m):
    return 3 ** (m // 2) * 2 ** (m % 2)


def canonical(word):
    names = {}
    return tuple(names.setdefault(c, len(names) + 1) for c in word)


def expand(states):
    """All words in the selected colour orbits."""
    return {tuple(p[c - 1] for c in w)
            for w in states for p in permutations(COLOURS)}


def admissible(m):
    return [w for w in product(COLOURS, repeat=m)
            if w == canonical(w) and all(w.count(c) % 2 == m % 2 for c in COLOURS)]


def pairings(positions):
    if not positions:
        yield ()
        return
    for j in range(1, len(positions)):
        rest = positions[1:j] + positions[j + 1:]
        for tail in pairings(rest):
            yield ((positions[0], positions[j]),) + tail


def switch_masks(states):
    """Each mask contains all states required by one possible matching.

    Fix a state and a colour pair. The corresponding paths must pair the
    relevant terminals. Swapping any subset of these disjoint paths gives
    another state. Different colour pairs are tested separately.
    """
    index = {w: i for i, w in enumerate(states)}
    tests = []
    for w in states:
        requirements = []
        for a, b in combinations(COLOURS, 2):
            loc = [i for i, x in enumerate(w) if x in (a, b)]
            choices = set()
            for matching in pairings(loc):
                mask = 0
                for subset in range(1 << len(matching)):
                    v = list(w)
                    for j, (x, y) in enumerate(matching):
                        if (subset >> j) & 1:
                            v[x] = a + b - v[x]
                            v[y] = a + b - v[y]
                    mask |= 1 << index[canonical(v)]
                choices.add(mask)
            requirements.append(tuple(sorted(choices)))
        tests.append(requirements)
    return tests


def model(m):
    """Free edges, preceded by a three-terminal vertex for odd m."""
    heads = list(permutations(COLOURS)) if m % 2 else [()]
    pairs = (m - len(heads[0])) // 2
    return {head + tuple(c for x in tail for c in (x, x))
            for head in heads for tail in product(COLOURS, repeat=pairs)}


def four_terminal_tree():
    """Two adjacent vertices, each with two terminals."""
    return {left + right for edge in COLOURS
            for left in permutations([c for c in COLOURS if c != edge])
            for right in permutations(left)}


def terminal_images(words):
    """All distinct state sets under relabelling of the terminals."""
    states = set(map(canonical, words))
    m = len(next(iter(states)))
    return {frozenset(canonical(w[i] for i in p) for w in states)
            for p in permutations(range(m))}


def check_tree(words, order):
    tree = {}
    for w in words:
        node = tree
        for i in order:
            node = node.setdefault(w[i], {})

    def walk(node, surplus, denominator):
        if not node:
            assert surplus >= len(order)
            assert denominator >= lower(len(order))
            return Fraction(1, denominator)
        d = len(node)
        return sum(walk(child, surplus + d - 1, denominator * d)
                   for child in node.values())

    assert walk(tree, 0, 1) == 1


def check_prescriptions(words, m):
    for t in range(m + 1):
        for indices in combinations(range(m), t):
            counts = Counter(tuple(w[i] for i in indices) for w in words)
            assert min(counts.values()) >= lower(max(0, m - 2 * t))


def exhaustive(m):
    """Test all nonempty subsets up to the predicted minimum, inclusive."""
    states = admissible(m)
    tests = switch_masks(states)
    target = (lower(m) + 5) // 6
    scanned = 0
    survivors = set()
    for size in range(1, target + 1):
        for rows in combinations(range(len(states)), size):
            scanned += 1
            selected = sum(1 << i for i in rows)
            if all(any(mask & selected == mask for mask in choices)
                   for i in rows for choices in tests[i]):
                assert size == target
                survivors.add(frozenset(states[i] for i in rows))

    assert scanned == sum(comb(len(states), d) for d in range(1, target + 1))
    expected = terminal_images(model(m))
    if m == 4:
        tree = four_terminal_tree()
        assert len(tree) == 12 and len(set(map(canonical, tree))) == 2
        expected |= terminal_images(tree)
    assert survivors == expected
    for support in survivors:
        words = expand(support)
        for order in permutations(range(m)):
            check_tree(words, order)
        check_prescriptions(words, m)
    print(f"{m:2d} {len(states):11d} {scanned:10d} {target:8d} {len(survivors):10d}")


def check_examples():
    for m in range(2, 15):
        words = model(m)
        assert len(words) == lower(m)
        assert len(set(map(canonical, words))) == (len(words) + 5) // 6
        check_tree(words, range(m))
        check_tree(words, sorted(range(m), key=lambda i: i % 2))
    print("Extremal constructions and two terminal orders, m = 2 through 14, passed.")


def check_gap():
    for m in range(4, 102, 2):
        bound = Fraction(3 * (m - 1) * lower(m), 3 * m - 5)
        assert bound <= 4 * lower(m) // 3
        if m >= 6:
            assert bound > lower(m) + 3
    print("Gap arithmetic for even m = 4 through 100 passed.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions are required. Run Python without -O.")
    print(" m  admissible    subsets  minimum  survivors")
    for length in range(2, 7):
        exhaustive(length)
    check_examples()
    check_gap()
