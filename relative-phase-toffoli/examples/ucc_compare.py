"""Does the saving survive UCC's own optimisation?

UCC runs custom passes after its default passes, which have already broken Toffolis into smaller
gates, so this pass has to run before ucc.compile(). This script compiles the same circuits with and
without the pass first, and prints two-qubit gate counts.

    pip install ucc
    python examples/ucc_compare.py path/to/circuit.qasm [more.qasm ...]

With no arguments it uses a small built-in example.
"""
import sys

import ucc
from qiskit import QuantumCircuit, qasm2
from qiskit.quantum_info import Operator
from qiskit.transpiler import PassManager

from relative_phase_toffoli import RelativePhaseToffoliPairs


def two_qubit_count(circuit: QuantumCircuit) -> int:
    return sum(1 for inst in circuit.data if inst.operation.num_qubits == 2)


def example() -> QuantumCircuit:
    qc = QuantumCircuit(5)
    qc.ccx(0, 1, 2); qc.cx(2, 3); qc.ccx(2, 4, 3); qc.t(0); qc.cz(1, 4); qc.rz(0.3, 2); qc.ccx(1, 0, 2)
    return qc


def main(paths):
    circuits = [(p, qasm2.load(p, custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS)) for p in paths]
    if not circuits:
        circuits = [("built-in example", example())]
    print(f"{'circuit':40s} {'UCC':>6s} {'pass+UCC':>9s} {'change':>8s}  check")
    for name, qc in circuits:
        plain = ucc.compile(qc)
        ours = ucc.compile(PassManager([RelativePhaseToffoliPairs()]).run(qc))
        a, b = two_qubit_count(plain), two_qubit_count(ours)
        check = "equivalent" if qc.num_qubits <= 12 and Operator(ours).equiv(Operator(qc)) else (
            "not checked (too wide)" if qc.num_qubits > 12 else "NOT EQUIVALENT")
        change = f"{100 * (b - a) / a:+.1f}%" if a else "n/a"
        print(f"{name[:40]:40s} {a:6d} {b:9d} {change:>8s}  {check}")


if __name__ == "__main__":
    main(sys.argv[1:])
