# relative-phase-toffoli

A Qiskit pass that finds a Toffoli and the later Toffoli that undoes it, and replaces both with 3-CNOT
relative-phase Toffolis when nothing in between can tell the difference. Each pair saves 6 CNOTs before
any other optimisation. Circuits without such pairs are left exactly as they are.

On the benchmark circuits in this repository that contain such pairs, it removed up to 41% of two-qubit
gates after Qiskit level 3 (see [`results/toffoli_pass/`](../results/toffoli_pass/)).

## Install

```
pip install "git+https://github.com/GuledMahamoud/heron-compiler-benchmarks#subdirectory=relative-phase-toffoli"
```

Needs Python 3.10+ and Qiskit 1.3 or later (tested with Qiskit 2.6.2).

## Use

As a pass, before layout and routing:

```python
from qiskit.transpiler import PassManager
from relative_phase_toffoli import RelativePhaseToffoliPairs

circuit = PassManager([RelativePhaseToffoliPairs()]).run(circuit)
```

As a Qiskit transpiler plugin, which runs the pass and then Qiskit's normal init stage:

```python
from qiskit.transpiler import generate_preset_pass_manager

pm = generate_preset_pass_manager(optimization_level=3, backend=backend, init_method="relative_phase_toffoli")
compiled = pm.run(circuit)
```

### Using with UCC

UCC runs `custom_passes` after its default passes, which have already broken Toffolis into smaller gates,
so the pass would find nothing there. Run it first instead:

```python
import ucc
from qiskit.transpiler import PassManager
from relative_phase_toffoli import RelativePhaseToffoliPairs

compiled = ucc.compile(PassManager([RelativePhaseToffoliPairs()]).run(circuit))
```

`examples/ucc_compare.py` prints two-qubit gate counts with and without the pass for your circuits.

## How it works

A relative-phase Toffoli R equals a Toffoli up to a diagonal phase (R = D·CCX) and costs 3 CNOTs instead
of 6 (Barenco et al. 1995; Maslov, PRA 93, 022311, 2016). When a Toffoli is later undone by a second
Toffoli on the same three qubits, both can become R and the stray phases cancel, provided every gate in
between is block-diagonal in the computational basis of the qubits it shares with the pair. The pass
checks that numerically on each gate's own matrix (gates up to 5 qubits), so it is not limited to a fixed
gate list. Gates it cannot check, measurements and classically conditioned gates stop the search.

## Checks

- At import, a self-check verifies the identity on a test circuit (`SELF_CHECK_OK`).
- `pytest` (after `pip install -e ".[test]"`) checks exact equivalence of rewritten circuits, that unsafe
  middles are left alone, and that the plugin is registered and exact.

## Licence

Apache 2.0.
