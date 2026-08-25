# SI2002 Formal Languages - Assignment 1
## DFA State Minimization (Kozen, Lecture 14)

**Student's full name:** Mateo Cadavid [COMPLETAR APELLIDO(S) COMPLETO(S)]
**Student's class number:** [COMPLETAR NÚMERO DE CLASE]

## Environment

- **Operating System:** Windows (tested on Windows 10/11, PowerShell)
- **Programming language:** Python 3 [COMPLETAR VERSIÓN EXACTA, ej. Python 3.12.1 — se obtiene con `python3 --version`]
- **Tools / libraries:** Standard Python interpreter (`python3`), plus the `matplotlib` package, used only to automatically draw the minimized automaton as a diagram when the program runs (see "About the diagrams" below). Install it once with:

```bash
pip install matplotlib
```

No other external tools or libraries are required.

## How to run

The program reads all input from standard input (stdin) and writes the results to standard output (stdout), following the format described in the assignment. Every time it runs, it also automatically pops up a window with a diagram of the minimized automaton for each case (see below) — no extra steps or flags needed.

**On Windows (PowerShell):**

```powershell
Get-Content test1.txt | python3 taller.py
```

**On Linux / macOS (or Windows using cmd.exe):**

```bash
python3 taller.py < test1.txt
```

Where `test1.txt` is a text file containing the input cases in the format specified by the assignment (number of cases, then for each case: number of states, alphabet, final states, and the transition table).

The required output is printed to the terminal, one line per test case, with the pairs of equivalent states in lexicographical order, e.g.:

```
(1, 2) (3, 4)
(1, 2) (3, 4) (3, 5) (4, 5)
(0, 3) (1, 4) (2, 5)
(0, 1)
```

## Explanation of the algorithm

The implementation follows the **marking algorithm** presented in Kozen (1997), *Automata and Computability*, Lecture 14 ("A Minimization Algorithm"), which is based on the equivalence relation `≈` defined in Lecture 13 ("DFA State Minimization").

Given a DFA `M = (Q, Σ, δ, s, F)` with no inaccessible states, two states `p, q ∈ Q` are **equivalent** (`p ≈ q`) if and only if, for every string `x ∈ Σ*`:

```
δ̂(p, x) ∈ F  ⟺  δ̂(q, x) ∈ F
```

That is, no string can be found that leads to an accepting state from one of them but not from the other. Instead of checking this directly over all (infinitely many) strings, the algorithm computes the equivalence by finding, incrementally, all pairs of states that **can be distinguished**, and taking everything that never gets marked as equivalent.

### Steps of the algorithm

1. **Build the table.** Consider all unordered pairs `{p, q}` with `p ≠ q`, all initially unmarked.
2. **Base case.** Mark `{p, q}` if exactly one of `p, q` is a final state (i.e. `p ∈ F` and `q ∉ F`, or vice versa). These pairs are distinguished by the empty string `ε`.
3. **Inductive step (fixed point).** Repeat the following until a full pass produces no new marks: for every still-unmarked pair `{p, q}`, if there exists a symbol `a ∈ Σ` such that `{δ(p, a), δ(q, a)}` is already marked, then mark `{p, q}` as well (because the string `a·x`, where `x` distinguishes `δ(p,a)` from `δ(q,a)`, also distinguishes `p` from `q`).
4. **Result.** When no more marks can be added (fixed point reached), `p ≈ q` if and only if `{p, q}` was never marked. These unmarked pairs are exactly the equivalent states that can be collapsed to minimize the automaton.

### Implementation details

- `delta` is stored as a Python dictionary mapping `(state, symbol) -> destination_state`.
- The set of marked pairs is stored as a Python `set` of tuples `(p, q)` with `p < q`, so each unordered pair is represented only once.
- Step 3 is implemented as a `while` loop that keeps making full passes over all unmarked pairs until one entire pass makes no new marks (fixed point), exactly as described by Kozen: a single pass is **not** sufficient in general, since marking a pair in the current pass may enable marking another pair later in the same pass or in a subsequent one.
- Final states and destinations are parsed as integers to allow direct numeric comparison, as required by the algorithm.

### Correctness notes (from Kozen)

- Pairs marked in step 2 are certainly not equivalent, since taking `x = ε` in the definition of `≈` already distinguishes them.
- The algorithm terminates because there are only `C(n,2)` possible pairs to mark, and every pass that does not terminate the loop must mark at least one new pair.
- The pairs left unmarked when the loop terminates are exactly the equivalent ones (Kozen, Lecture 14, Theorem — correctness of the marking algorithm).

## Optional feature: printing automata as diagrams

As an additional feature (Section 5 of the assignment, optional), the program **automatically draws a diagram** of the **minimized** automaton for every test case, each time it runs — right after printing the required output, a window pops up showing all the diagrams side by side.

How it works:

1. After computing the equivalent pairs for a case, the states are **collapsed** using a union-find (disjoint set union) structure, so that equivalence is applied transitively, producing the transition table of the minimized automaton `M/≈`.
2. Each minimized automaton is drawn with `matplotlib` (circles for states, double circles for accepting states, an arrow for the initial state, and curved arrows with labels for transitions), directly in a pop-up window — nothing is saved to disk, and there is nothing to paste anywhere.

This never interferes with the required output: the diagram window only opens **after** the required lines have already been printed to stdout, so the automatic grader — which only reads stdout — is unaffected either way. If `matplotlib` is not installed, the program prints a short warning to stderr and simply skips the diagram, without changing the required output.

## Files included

- `taller.py` — main implementation.
- `README.md` — this file.