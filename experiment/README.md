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
