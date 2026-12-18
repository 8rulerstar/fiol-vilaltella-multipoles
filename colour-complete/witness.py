"""Build a standalone, self-verifying witness viewer. Run from this directory."""
from multipoles import BASE3, extend, colour, verify_word, parity, COLORS, digits
from itertools import product
from pathlib import Path
import json

graph = extend(extend(BASE3))
n, edges, hosts = graph
words = {}
for w in product(COLORS, repeat=7):
    if parity(w):
        proof = colour(graph, w)
        verify_word(graph, w, proof)
        words[digits(w)] = digits(proof)
assert n == 21 and len(words) == 546
s = Path("viewer.template").read_text()
for k, v in (("EDGES", edges), ("HOSTS", hosts), ("WORDS", words)):
    s = s.replace("@@" + k + "@@", json.dumps(v, separators=(',', ':')))
Path("witness.html").write_text(s)
print("Wrote 546 checked witnesses on the 21-vertex construction.")
