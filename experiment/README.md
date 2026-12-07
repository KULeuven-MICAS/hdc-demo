# Experiments

Quick checks of demo ideas before they become interactive pages.

## addition.py: single-digit addition as an HDC lookup memory

One fact "a + b = c" is stored as a record built from `a, PLUS, b, EQ, c`.
All 100 facts are bundled into one database `F`. The query "a + b =" is unbound from `F`
and cleaned up against the number codebook 0..18.

Results (binary HVs, majority bundle of 100 records):

| variant | what it does | D = 1,024 | D = 4,096 | D = 10,000 |
|---|---|---|---|---|
| `xor` | a × PLUS × b × EQ × c, as proposed | 28% | 37% | 40% |
| `rho_b` | second operand permuted once | 36% | 56% | 56% |
| `slots` | each position has its own permutation | 74% | 100% | 100% |

Why `xor` fails at any D: XOR is commutative and self-inverse, and operands, answers and
tens digits all reuse the same digit vectors. Many records unbind to an exact codebook item
for the wrong question, e.g. `a × a = 0`, so every double (1+1, 2+2, ...) has the same key.
`slots` removes all of these exact aliases; what remains is ordinary bundling noise, which
falls with D. With only 25 facts (a, b in 0..4), `slots` is 100% correct already at D = 1,024.

## addition_missing.py: fill in any missing digit

Same `slots` encoding. Each record is one XOR product, so any slot can be recovered from the
others: `unknown = rho^-k(F xor known slots)`, then cleanup against the digits 0..9.

| D | a missing (? + 8 = 15) | b missing | tens missing (7 + 8 = ?5) | units missing |
|---|---|---|---|---|
| 1,024 | 82% | 83% | 84% | 81% |
| 4,096 | 99.6% | 100% | 100% | 100% |
| 10,000 | 100% | 100% | 100% | 100% |

Two unknowns at once (`? + ? = 15`, D = 10,000): the closest operand pairs are exactly
9+6, 6+9, 8+7, 7+8 (distances 0.45 to 0.47), and everything else is at about 0.49.
The memory returns every fact that fits.

## char_recog.py: character recognition (from hypercorex)

Re-implementation of `hdc_exp/char_recog.py` ("bind" encoding, random item memory) from
KULeuven-MICAS/hypercorex, branch `hypercorex_v1`. Data: `interactive/data/characters.txt`
(26 letters, 7 x 5 pixels). One clean image per letter, so training = encoding 26 images (~ms).

| flipped pixels | 0 | 1 | 2 | 3 | 4 | 6 | 8 |
|---|---|---|---|---|---|---|---|
| D = 256 | 100% | 96% | 96% | 85% | 88% | 73% | 58% |
| D = 1,024 | 100% | 98% | 98% | 92% | 94% | 86% | 73% |

Closest classes: G/O, N/W, M/N, D/O, which differ by only 2 pixels in the images.

## Language recognition (py/lang_train.py)

Binary HDC, D = 8,192, letter 4-grams (rho^k shift per place, XOR bind), random item memory
(seed 2026), 999 training sentences per language as in hypercorex `lang_recog.py`.
Test accuracy: **96.4%** on 20,979 test sentences (21 languages); lowest are Czech (85.7%) and
Slovak (86.1%), which are mostly confused with each other. Of the 105 demo sentences, 102 are
correct (misses: Czech->Slovak, Slovak->Czech, Swedish->Danish).

## resonator_scene.py: resonator network on a symbolic scene

MAP (bipolar) vectors, 4 factors (7 colours, 10 digits, rows, columns), up to 3 objects per scene,
explain-away after each object. Starting from the raw superposition of each codebook and updating
the factors one after another matters: thresholding the start, or updating all factors at once,
drops 3-object accuracy at N = 1,000 from 100% to 25-95%.

| setting (3 objects unless noted) | all objects found |
|---|---|
| 3 x 3 grid, N = 1,000 (1, 2 or 3 objects) | 100% (about 3 iterations) |
| 3 x 3 grid, N = 500 / 250 | 88% / 45% |
| noise: similarity 0.9 / 0.7 / 0.5, N = 1,000 | 92% / 42% / 5% |
| 5 x 5 / 7 x 7 / 9 x 9 grid, N = 1,000 | 67% / 33% / 23% |

Check-and-restart: occasionally (about 5% of scenes, at any N) the loops agree on a spurious mix of
parts of different objects. That answer does not correlate with s (dot / N < 0.5), so the search
restarts from a randomly weighted superposition (up to 4 attempts). With it: 3 x 3 grid, 3 objects:
99-100% for N = 1,000 to 8,000; N = 1,000 with 5 x 5 / 7 x 7 / 9 x 9 grids: 95% / 88% / 82%.
