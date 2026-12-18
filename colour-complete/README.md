# Minimum order of colour-complete cubic multipoles

18 December 2026 · Unreviewed research draft

[Six-page paper](paper.pdf) · [LaTeX source](paper.tex) · [Interactive certificate in Korean](witness.html) · [Related paper on minimum boundary states](../)

How many internal vertices does a cubic multipole need to realise every parity-admissible boundary colouring? This is the minimum-order question studied in [Fiol and Vilaltella, Theorem 3.3](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v22i1p45/pdf#page=6). The draft combines a construction with computer-assisted lower bounds.

| Labelled terminals | Admissible words | States up to colour permutation | Minimum order |
| ---: | ---: | ---: | ---: |
| 5 | 60 | 10 | 11 |
| 6 | 183 | 31 | 18 |
| 7 | 546 | 91 | 21 |

For odd $m\ge 5$ the bounds are $2m+1\le n(m)\le 5m-14$. For even $m\ge 6$ they are $2m\le n(m)\le 5m-12$.

## Inspect a construction

Download [witness.html](witness.html) and open it locally in a browser. It checks all 546 admissible words on the 21-vertex example. Use the selector to explore the 91 states, or change terminal colours individually. This certifies the upper bound. The lower bound uses the separate search below.

## Reproduce the checks

Run the following from this directory. Use Python 3.9 or later, a recent Node.js and Clang or GCC with C++17. No third-party libraries are required. Keep assertions enabled. The argument to the C++ search sets the worker count.

```sh
python3 multipoles.py --table
python3 audit_cores.py > audit.new
diff -u audit.log audit.new
node small_cases.js > small.new
diff -u small.log small.new
c++ -O3 -std=c++17 -pthread seven.cpp -o seven
./seven 3 > seven.new
diff -u verified.txt seven.new
```

- [Construction checker](multipoles.py) verifies each labelled word at orders 11, 18 and 21 and all 81 inputs to the ten-vertex extension.
- [Small cases](small_cases.js) checks the lower bounds for five and six terminals and the seven-terminal cases through order 15.
- [Seven-terminal search](seven.cpp) tests 86,863,953 retained markings through order 19. It compares the spanning-tree calculation with direct colouring on 1,644 samples and on the full 21-vertex example.
- [Independent core generator](audit_cores.py) uses three expansion rules and explicit isomorphisms to check all 628 unmarked core classes against the C++ enumeration. Its docstring gives the reduction proof.

Different markings can be related by graph symmetries. Table 3 counts the actual tests. The last 92 entries in each block of [the search log](verified.txt) count first failures on each of the 91 states and then successes.

Run `python3 witness.py` to regenerate the offline viewer. Run `tectonic paper.tex` to rebuild the PDF.

OpenAI Codex assisted with the arguments, programs and text. This draft has not been peer reviewed. No claim of priority is made.
