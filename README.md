# Minimum boundary states of Tait-colourable cubic multipoles

**8rulerstar** · 18 December 2026 · Unreviewed preprint

[Read the four-page paper](paper/main.pdf) · [LaTeX source](paper/main.tex) · [Lean proof of the counting step](lean/Boundary.lean) · [Finite checks](verify.py)

**Extension to arbitrary degree.** [Minimum boundary states of regular graph fragments](all-q/) gives the two parity-dependent minima for every $q \ge 3$ and classifies equality. [Eight-page preprint](all-q/paper.pdf) · [Checks of the numerical inequalities](all-q/Short.lean)

**Companion paper.** [Minimum order of colour-complete cubic multipoles](colour-complete/) studies the fewest internal vertices needed to realise every admissible boundary colouring. It includes the [paper](colour-complete/paper.pdf), constructions and reproducible searches for five, six and seven terminals.

How few boundary colourings can a cubic graph fragment admit if it admits at least one?
Fiol and Vilaltella computed the state count for fragments with the fewest internal vertices and conjectured that it is minimal among all Tait-colourable fragments with the same number of terminals.
The conjecture appears [immediately after Theorem 4.2 on page 10](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v22i1p45/pdf#page=10) of their [2015 paper](https://doi.org/10.37236/3629).

## Result

The preprint gives a proof for every $m \ge 2$. Terminals are labelled. An extendible word records their colours once, regardless of the number of internal extensions. A state identifies words related by a global permutation of the three colours. For example, `1122` and `3311` give the same state, while `1212` gives another.

| Terminals ($r \ge 1$) | Minimum words | Minimum states | Example attaining both |
| --- | ---: | ---: | --- |
| $2r$ | $3^r$ | $(3^{r-1}+1)/2$ | $r$ free edges |
| $2r+1$ | $2\cdot 3^r$ | $3^{r-1}$ | One vertex with three terminals and $r-1$ free edges |

Theorem 2 classifies the extremal sets of words up to a fixed relabelling of the terminals. At four terminals there is a second way to attain the minimum of two states. Two adjacent internal vertices with two terminals each give 12 words, while two free edges give nine.

## Key step

Read the terminals in any order and build a tree of the prefixes of extendible words. Fix a leaf and one internal colouring extending it. Across the three colour pairs there are exactly $m$ open two-colour paths. Assign each path to the first of its two terminals. Swapping the colours on that path gives another choice there while preserving the earlier prefix.

If $d_i$ is the number of children at step $i$ on the route to the leaf, then

$$
\sum_{i=1}^{m}(d_i-1)\ge m.
$$

Choosing a child uniformly at each node gives the leaf probability $1/\prod_i d_i$. Bounding this probability and summing over all leaves gives the sharp lower bound. Figure 1 in the paper shows the argument for five terminals.

## Verification

Run the following commands from the repository root.

```sh
python3 verify.py
(cd lean && lean Boundary.lean)
```

**Python 3.10 or later** uses only the standard library. For each $m$ from 2 through 6 the script enumerates nonempty subsets of parity-admissible states up to the proposed minimum. For each word and each colour pair, it tests whether some pairing of the relevant terminals permits switching every subset of its pairs within the candidate set. This is a necessary condition for realisability. The enumeration is over state sets, with no enumeration of internal graphs.

| Terminals | Admissible states | Subsets tested | Minimum states | Surviving sets |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 1 | 1 | 1 | 1 |
| 3 | 1 | 1 | 1 | 1 |
| 4 | 4 | 10 | 2 | 6 |
| 5 | 10 | 175 | 3 | 10 |
| 6 | 31 | 206,367 | 5 | 15 |

The survivors are compared with all terminal relabellings of the examples. The script checks every terminal order and every extendible partial prescription on those survivors. It also checks the constructions through 14 terminals and the arithmetic of the even gap bound through 100 terminals.

**Lean 4.19.0** uses only `Std`. The file defines `HasSwitchCounts` and proves a lower bound on the leaves of a tree given these counts on every route. With the additional inequality `leaves t ≤ 6 * states` it derives both state bounds. The printed axiom lists for `labeled`, `even_states` and `odd_states` contain only `propext` and `Quot.sound`. The path-switching argument that supplies the counts, the colour-orbit interpretation, the constructions and the equality classification are proved in the paper and are outside the Lean formalisation.

## Building the paper

The PDF and the vector figure are included. To rebuild the paper with [Tectonic](https://tectonic-typesetting.github.io/) run

```sh
tectonic paper/main.tex
```

To regenerate Figure 1 before compiling, run `python3 paper/figure.py` with ReportLab installed. The figure was generated with ReportLab 5.0.1. ReportLab is optional for the mathematical checks and for compiling with the supplied figure.

OpenAI Codex assisted in developing the proof, preparing the text and implementing the checks. This preprint has not undergone peer review.
