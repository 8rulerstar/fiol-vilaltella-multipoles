#!/usr/bin/env python3
"""Independently enumerate cubic cores and compare with the seven.cpp classes.

Run python3 audit_cores.py beside seven.cpp. Requires a C++17 compiler called
c++ or set CXX to the compiler path. Python uses only its standard library.
The C++ fragment prints just the core representatives. It does no marking or
colouring search. No modification of seven.cpp is necessary.

Proof of the expansion rules. Start with two vertices and three parallel
edges. In a connected loopless cubic multigraph of larger order, a parallel
pair can have distinct outer neighbours. In that case remove the two ends of
the pair and join the outer neighbours. The inverse is move D below.

If a parallel pair exists but none is of that first kind, the two ends of
a pair have a common neighbour x, with one further neighbour z. The other
neighbours p,q of z are distinct. Otherwise the pair z,p would be of the
first kind, since x is already saturated and cannot be p's other neighbour.
Remove the original pair, x and z and join p to q. The inverse is move P.

If the graph is simple, pick any cycle edge. Delete it and suppress its two
ends. Neither suppression creates a loop. The two resulting edge occurrences
are distinct even if they are parallel. The inverse is move S. All reductions
preserve connectivity and cubic degrees, and allow parallel edges. Thus the
three moves suffice by induction. Each move also preserves these conditions.

An isomorphism test uses numbers of closed walks as a filter only. To discard
a candidate it must match the full adjacency matrix, including multiplicities,
under an explicit vertex bijection.
"""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import subprocess


def expansions(n, families):
    """Edges are individual occurrences, including parallel copies."""
    a, b = n - 2, n - 1
    for graph in families[n - 2]:
        # S. Subdivide two distinct edges and connect the new vertices.
        for i, j in combinations(range(len(graph)), 2):
            u, v = graph[i]
            p, q = graph[j]
            rest = graph[:i] + graph[i + 1:j] + graph[j + 1:]
            yield rest + ((u, a), (a, v), (p, b), (b, q), (a, b))
        # D. Insert a double edge in series.
        for i, (u, v) in enumerate(graph):
            rest = graph[:i] + graph[i + 1:]
            yield rest + ((u, a), (a, b), (a, b), (b, v))
    if n >= 6:
        # P. Subdivide once and attach a triangle with one doubled edge.
        z, x = n - 4, n - 3
        for graph in families[n - 4]:
            for i, (p, q) in enumerate(graph):
                rest = graph[:i] + graph[i + 1:]
                yield rest + ((p, z), (z, q), (z, x), (x, a), (x, b),
                              (a, b), (a, b))


def describe(n, edges):
    if len(edges) != 3 * n // 2:
        raise ValueError('incorrect number of edges')
    adj = [[] for _ in range(n)]
    matrix = [[0] * n for _ in range(n)]
    for u, v in edges:
        if u == v or not (0 <= u < n and 0 <= v < n):
            raise ValueError('invalid edge')
        adj[u].append(v)
        adj[v].append(u)
        matrix[u][v] += 1
        matrix[v][u] += 1
    if any(len(neighbours) != 3 for neighbours in adj):
        raise ValueError('noncubic graph')

    def next_power(rows):
        return [[x + y + z for x, y, z in zip(rows[u], rows[v], rows[w])]
                for u, v, w in adj]

    square = next_power(matrix)
    cube = next_power(square)
    # Diagonal entries of A^2,...,A^6. Symmetry lets us use row products.
    colours = []
    for i, (s, t) in enumerate(zip(square, cube)):
        colours.append((s[i], t[i], sum(x*x for x in s),
                        sum(x*y for x, y in zip(s, t)), sum(y*y for y in t)))
    return tuple(sorted(colours)), (matrix, colours)


def isomorphic(left, right):
    a, ca = left
    b, cb = right
    n = len(ca)
    choices = [[v for v in range(n) if cb[v] == ca[u]] for u in range(n)]
    order = []
    remaining = set(range(n))
    while remaining:
        u = min(remaining, key=lambda u: (len(choices[u]),
                                         -sum(a[u][v] for v in order), u))
        order.append(u)
        remaining.remove(u)
    image = [-1] * n
    used = [False] * n

    def match(depth):
        if depth == n:
            return True
        u = order[depth]
        for v in choices[u]:
            if used[v]:
                continue
            if any(a[u][w] != b[v][image[w]] for w in order[:depth]):
                continue
            image[u] = v
            used[v] = True
            if match(depth + 1):
                return True
            used[v] = False
        return False

    return match(0)


def solver_representatives():
    directory = Path(__file__).resolve().parent
    source = directory / 'seven.cpp'
    if not source.exists():
        source = directory.parent / 'seven.cpp'
    # Compile the original includes, Edge, Graph and Cores definitions only.
    cpp, marker, _ = source.read_text().partition('// Representatives under the six global')
    if not marker:
        raise ValueError('cannot locate end of core generator')
    cpp += r"""
int main() {
    for(int k : {4,6,8,10,12}) {
        Cores gen(k);
        for(const auto& g: gen.graphs) {
            cout << k;
            for(auto e : g) cout << ' ' << e.u << ' ' << e.v;
            cout << '\n';
        }
    }
}
"""
    with TemporaryDirectory(dir=directory) as tmp:
        binary = str(Path(tmp) / 'dump_cores')
        compiler = os.environ.get('CXX', 'c++')
        subprocess.run([compiler, '-O3', '-std=c++17', '-x', 'c++', '-',
                        '-o', binary], input=cpp, text=True, check=True)
        output = subprocess.check_output([binary], text=True)
    result = defaultdict(list)
    for line in output.splitlines():
        n, *data = map(int, line.split())
        if n not in (4, 6, 8, 10, 12) or len(data) != 3*n:
            raise ValueError('unexpected graph record')
        result[n].append(tuple(zip(data[::2], data[1::2])))
    return result


def main():
    expected = solver_representatives()
    families = {2: [((0, 1),) * 3]}
    print('k  expansions  distinct  solver  matched')
    for n in (4, 6, 8, 10, 12):
        buckets = defaultdict(list)
        families[n] = []
        tried = 0
        for graph in expansions(n, families):
            tried += 1
            key, candidate = describe(n, graph)
            if any(isomorphic(candidate, rep) for rep in buckets[key]):
                continue
            families[n].append(graph)
            buckets[key].append(candidate)
        # Remove a representative when matched to enforce a bijection.
        matched = 0
        for graph in expected[n]:
            key, target = describe(n, graph)
            for i, rep in enumerate(buckets[key]):
                if isomorphic(target, rep):
                    buckets[key].pop(i)
                    matched += 1
                    break
            else:
                raise ValueError(f'unmatched or duplicated solver graph at k={n}')
        if any(buckets.values()):
            raise ValueError(f'independent graph absent from solver at k={n}')
        print(f'{n:2d} {tried:11d} {len(families[n]):9d} {len(expected[n]):7d} {matched:8d}')
    print('All core classes agree by explicit isomorphism.')


if __name__ == '__main__':
    main()
