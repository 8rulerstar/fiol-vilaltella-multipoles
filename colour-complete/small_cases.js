// Run with node small_cases.js. No third-party dependencies.
//
// A complete cubic m-pole realizes every parity-admissible boundary word.
// n counts internal vertices, including the m incident with terminals.
// We search for a smallest example. The following reductions explain coverage.
//
// 1. Any assignment to at most m-2 terminals can be completed to an admissible
//    word. In the Klein four-group any required sum is the sum of two nonzero
//    elements. Thus no free edge or shared terminal vertex is possible. A
//    disconnected boundary would have a component with 1..3 terminals where
//    the sum could be prescribed nonzero. Omit components without terminals.
// 2. Three consecutive terminal vertices are impossible (prescribe a,b,a).
//    Suppress the m terminal vertices after removing their pendant edges.
//    This leaves a connected cubic core on k = n-m ordinary vertices. Each
//    core edge has zero, one or two marked subdivisions. A loop with zero
//    marks is uncolourable. A loop with two fails for equal terminal colours.
//    A loop with one is a digon before suppression. Remove the two vertices
//    of that digon and put the terminal on the external edge. The two outer
//    colours agree, and either order of the other two colours fills the digon,
//    preserving the full support in a smaller graph. Parallel edges are kept.
// 3. At most two marked edges can meet at any vertex. Otherwise assign the
//    nearest terminal on each of the three edges the same colour, leaving
//    only two colours for the vertex. Each marked edge has at most two marks.
//    Thus k >= ceil(m/2) by counting marked edge endpoints. The degree sum
//    forces k to be even, so k >= 4 for m = 5, 6 or 7.
//    For six or seven terminals, no two doubly marked edges can meet. Prescribe
//    a,b (distinct, near to far) on both, forcing b at both incidences.
//    A doubly marked edge MAY meet a singly marked one.
// 4. Edge markings order the terminals. Completeness is invariant under
//    every terminal permutation, so no label permutation search is necessary.

"use strict";
const assert = require("node:assert/strict");

// The code of a labelling is the full adjacency list, including multiplicities.
// Try every root and every order of first discovery of previously unseen
// neighbours. Equal codes necessarily describe isomorphic graphs. Prefix
// pruning only skips labellings that cannot improve the lexicographic minimum.
function graphCode(adj) {
  let best = null;
  const order = [];
  function visit(i, prefix) {
    if (best !== null && prefix > best.slice(0, prefix.length)) return;
    if (i === adj.length) {
      best = prefix;
      return;
    }
    const row = adj[order[i]];
    function permute(rest) {
      if (!rest.length) {
        const encoded = row.map(v => String.fromCharCode(65 + order.indexOf(v)));
        visit(i + 1, prefix + encoded.sort().join(""));
        return;
      }
      for (const v of rest) {
        order.push(v);
        permute(rest.filter(w => w !== v));
        order.pop();
      }
    }
    permute([...new Set(row.filter(v => !order.includes(v)))]);
  }
  for (let root = 0; root < adj.length; ++root) {
    order.push(root);
    visit(0, "");
    order.pop();
  }
  return best;
}

// Number vertices consecutively as discovered in a breadth-first traversal.
// When finishing vertex i, its remaining neighbours have indices > i, either
// already discovered or the next unused index. Visit in nondecreasing order,
// allowing repeats. Every connected loopless cubic multigraph has such a
// labelling. The representative list is deduplicated only after completion.
function cores(k) {
  const adj = Array.from({length: k}, () => []);
  const seen = new Set(), graphs = [];
  function fill(i, last, lower) {
    if (i === k) {
      const code = graphCode(adj);
      if (!seen.has(code)) {
        seen.add(code);
        graphs.push(adj.flatMap((row, u) => row.filter(v => v > u).map(v => [u, v])));
      }
      return;
    }
    if (i > last) return;
    if (adj[i].length === 3) {
      fill(i + 1, last, i + 2);
      return;
    }
    for (let v = lower; v <= Math.min(last + 1, k - 1); ++v) {
      if (adj[v].length === 3) continue;
      adj[i].push(v);
      adj[v].push(i);
      fill(i, Math.max(last, v), v);
      adj[v].pop();
      adj[i].pop();
    }
  }
  fill(0, 0, 1);
  return graphs;
}

// Two bits per terminal. Colours 1,2,3 are the nonzero Klein four-elements.
// Replace the first colour seen by 1, the next by 2, and the final one by 3.
// Label the admissible states with consecutive positive integers.
function stateTable(m) {
  const stateBit = new Uint8Array(4 ** m);
  const names = new Map();
  for (let word = 0; word < stateBit.length; ++word) {
    const colours = Array.from({length: m}, (_, i) => (word >> (2*i)) & 3);
    if (colours.includes(0) || colours.reduce((x, y) => x ^ y, 0)) continue;
    const labels = [...new Set(colours)];
    const canonical = colours.map(x => labels.indexOf(x) + 1).join("");
    if (!names.has(canonical)) names.set(canonical, 1 + names.size);
    stateBit[word] = names.get(canonical);
  }
  assert.equal(names.size, {5: 10, 6: 31, 7: 91}[m]);
  return {m, stateBit, full: names.size};
}
const permutations = [[1,2,3], [1,3,2], [2,1,3], [2,3,1], [3,1,2], [3,2,1]];

// Assign one permutation of the three colours to the half-edges of each
// core vertex. The first can be fixed by global colour symmetry. Check each
// edge as soon as both endpoint colours x,y are known. The subdivisions of
// different edges can be filled independently.
function makeEvaluator(k, edges, {m, stateBit, full}) {
  const degree = new Int8Array(k);
  const incoming = Array.from({length: k}, () => []);
  edges.forEach(([u,v], e) => {
    assert(u < v);
    incoming[v].push({u, left: degree[u]++, right: degree[v]++, e});
  });
  assert(degree.every(d => d === 3));
  const assigned = Array(k), shift = new Int8Array(edges.length);
  let marks, support;
  const seen = new Uint8Array(full + 1);
  function visit(v, word) {
    if (v === k) {
      if (!stateBit[word]) throw Error("Invalid boundary word");
      if (!seen[stateBit[word]]) { seen[stateBit[word]] = 1; ++support; }
      return;
    }
    next: for (let p = 0; p < (v === 0 ? 1 : 6); ++p) {
      const perm = permutations[p];
      let w = word, alternative = 0, second = 0;
      for (let i = 0; i < incoming[v].length; ++i) {
        const {u, left, right, e} = incoming[v][i];
        const x = assigned[u][left], y = perm[right], pos = shift[e];
        if (marks[e] === 0) {
          if (x !== y) continue next;
        } else if (marks[e] === 1) {
          if (x === y) continue next;
          w |= (x ^ y) << pos;
        } else if (x !== y) {
          // The middle edge must have the third colour.
          w |= (y | (x << 2)) << pos;
        } else {
          // Both terminals take the same colour, either of the other two.
          // Multiplication by 5 duplicates a two-bit colour in adjacent slots.
          // XOR with x exchanges the other two colours. By reduction 3, at
          // most two incoming edges at v can have marks.
          const a = x === 1 ? 2 : 1;
          w |= (5 * a) << pos;
          if (alternative) second = (5 * x) << pos;
          else alternative = (5 * x) << pos;
        }
      }
      assigned[v] = perm;
      visit(v + 1, w);
      if (alternative) visit(v + 1, w ^ alternative);
      if (second) {
        visit(v + 1, w ^ second);
        visit(v + 1, w ^ second ^ alternative);
      }
      if (support === full) return;
    }
  }
  return function evaluate(marking) {
    marks = marking;
    let bits = 0;
    for (let i = 0; i < edges.length; ++i) {
      shift[i] = bits;
      bits += 2 * marks[i];
    }
    assert.equal(bits, 2 * m);
    support = 0;
    seen.fill(0);
    visit(0, 0);
    return support;
  };
}

// No pruning by colour counts or by possible symmetries of the markings.
// Choose the next marked edge in increasing index order and try both sizes
// when reduction 3 permits them. Unchosen edges have zero marks.
function search(k, table, exploratory = false) {
  const {m, full} = table;
  const graphs = cores(k);
  let tried = 0, maximum = 0, complete = 0;
  for (const edges of graphs) {
    const evaluate = makeEvaluator(k, edges, table);
    const marks = new Int8Array(edges.length), used = new Int8Array(k);
    function choose(start, left, doubleEndpoints) {
      if (!left) {
        ++tried;
        const count = evaluate(marks);
        maximum = Math.max(maximum, count);
        if (count === full) {
          ++complete;
          console.log("Complete example", edges, Array.from(marks));
        }
        return;
      }
      for (let e = start; 2 * (edges.length - e) >= left; ++e) {
        const [a,b] = edges[e], ends = (1 << a) | (1 << b);
        if (used[a] === 2 || used[b] === 2) continue;
        ++used[a]; ++used[b];
        marks[e] = 1;
        choose(e + 1, left - 1, doubleEndpoints);
        if (left >= 2 && (m === 5 || !(doubleEndpoints & ends))) {
          marks[e] = 2;
          choose(e + 1, left - 2, doubleEndpoints | ends);
        }
        marks[e] = 0;
        --used[a]; --used[b];
      }
    }
    choose(0, m, 0);
  }
  console.log([m, k + m, k, graphs.length, tried, maximum, complete].join("\t"));
  if (!exploratory) assert.equal(complete, 0);
}

// Positive control and upper bound. Subdivide each edge in this list the
// indicated number of times and attach a terminal to each new vertex.
const witness = [
  [0,2], [0,4], [0,5], [1,3], [1,4], [1,5], [2,3], [2,3], [4,7],
  [5,9], [6,7], [6,10], [6,11], [7,8], [8,9], [8,11], [9,10], [10,11]
];
const marking = [0,0,0,0,0,0,2,0,0,0,0,0,1,1,0,0,1,1];
const six = stateTable(6);
assert.equal(makeEvaluator(12, witness, six)(marking), six.full);
console.log("18-vertex witness passed all 31 states.");
console.log("m\tn\tk\tcores\ttried\tmax\tcomplete");
const seven = stateTable(7);
const args = process.argv.slice(2);
if (args.length === 0) {
  search(4, stateTable(5));
  for (const k of [4, 6, 8, 10]) search(k, six);
  for (const k of [4, 6, 8]) search(k, seven);
} else if (args.length === 2 && args[0] === "--seven" && ["10", "12"].includes(args[1])) {
  // Exploratory mode. These larger cases are outside the default check.
  // Prints every hit, with no assumption of nonexistence. k=12 can be slow.
  search(Number(args[1]), seven, true);
} else {
  throw Error("Usage: node small_cases.js [--seven 10|12]");
}
