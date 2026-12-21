# Minimum boundary states of regular graph fragments

**8rulerstar** · 21 December 2026 · Unreviewed preprint

[Read the paper](paper.pdf) · [LaTeX source](paper.tex) · [Python checks](short.py) · [Lean checks](Short.lean)

How few boundary colourings can a graph fragment have when every internal vertex has degree $q$ and every colour occurs once there? Assume $q \ge 3$ and at least one proper colouring. Terminals are numbered. A **word** records the colours at the terminals once, irrespective of the number of internal extensions. A **state** groups words that differ only by a global permutation of colours.

| Internal vertices | Terminals | Minimum words | Minimum states | Example |
|---|---|---|---|---|
| Even | $2r$, $r \ge 1$ | $q^r$ | $B_q(r)$ | $r$ free edges |
| Odd | $q+2t$, $t \ge 0$ | $q!\,q^t$ | $q^t$ | One star with $q$ leaves and $t$ free edges |

Here $B_q(r)$ counts partitions of $r$ elements into at most $q$ nonempty blocks. We allow disconnected fragments and parallel edges. The number of internal vertices may vary within each row. When both rows are feasible, take the smaller value in the relevant column. For four colours, the minimum state count is four at six terminals and fifteen at eight terminals. Different rows attain those minima.

The paper classifies the boundary sets attaining equality. In the even row at four terminals a second type attains the minimum state count. The gadget realising this type and its two supported patterns appear in [Cai, Guo and Williams, Figure 5 and proof of Theorem 4.8](https://arxiv.org/pdf/1404.4020v1#page=14).

The [original conjecture of Fiol and Vilaltella](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v22i1p45/pdf#page=10) concerns the cubic case. The [shorter three-colour proof](../paper/main.pdf) is available separately.

## Reproduce the checks

From this directory, use Python 3.10 or later without optimisation and Lean 4.19.0 with its standard library.

~~~sh
python3 short.py
lean Short.lean
~~~

Python prints the rational comparisons and ends with `PASS`. Lean proves `BoundaryAudit.constants` by kernel reduction and prints its axiom dependencies. Both files check the finite inequalities in Sections 4 and 6. The graph arguments, analytic estimates, induction and equality classification remain mathematical proofs in the paper. The theorem as a whole has not been formalised in Lean.

To rebuild the PDF, run `tectonic paper.tex`. OpenAI Codex assisted with the proof, writing and verification code. No claim of priority is made.
