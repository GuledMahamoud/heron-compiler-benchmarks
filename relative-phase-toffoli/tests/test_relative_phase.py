from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Operator
from qiskit.transpiler import PassManager, generate_preset_pass_manager
from qiskit.transpiler.preset_passmanagers.plugin import list_stage_plugins

from relative_phase_toffoli import SELF_CHECK_OK, RelativePhaseToffoliPairs, relative_phase_rewrite

BASIS = ["cx", "rz", "sx", "x", "h", "t", "tdg"]


def two_qubit_count(circuit: QuantumCircuit) -> int:
    return sum(1 for inst in circuit.data if inst.operation.num_qubits == 2)


def pair_with_safe_middle() -> QuantumCircuit:
    """A compute/uncompute Toffoli pair whose middle commutes with any phase on its three qubits."""
    qc = QuantumCircuit(5)
    qc.ccx(0, 1, 2)
    qc.cx(2, 3)          # the target is only a control here
    qc.ccx(2, 4, 3)
    qc.t(0)
    qc.cz(1, 4)
    qc.rz(0.3, 2)
    qc.ccx(1, 0, 2)      # same pair, controls in the other order
    return qc


def test_self_check_passes():
    assert SELF_CHECK_OK


def test_safe_pair_is_rewritten_exactly_and_saves_cnots():
    qc = pair_with_safe_middle()
    new = relative_phase_rewrite(qc)
    assert new is not None
    assert Operator(new).equiv(Operator(qc))
    before = two_qubit_count(transpile(qc, basis_gates=BASIS, optimization_level=0))
    after = two_qubit_count(transpile(new, basis_gates=BASIS, optimization_level=0))
    assert before - after == 6   # two Toffolis at 6 CNOTs each become two at 3 each


def test_unsafe_middle_is_left_alone():
    qc = QuantumCircuit(3)
    qc.ccx(0, 1, 2)
    qc.h(2)              # not diagonal on the target: the stray phase would show
    qc.ccx(0, 1, 2)
    assert relative_phase_rewrite(qc) is None


def test_circuit_without_pairs_is_unchanged():
    qc = QuantumCircuit(3)
    qc.ccx(0, 1, 2)
    qc.cx(0, 1)
    assert relative_phase_rewrite(qc) is None
    out = PassManager([RelativePhaseToffoliPairs()]).run(qc)
    assert out == qc


def test_transpiler_pass_is_exact():
    qc = pair_with_safe_middle()
    out = PassManager([RelativePhaseToffoliPairs()]).run(qc)
    assert Operator(out).equiv(Operator(qc))


def test_init_plugin_is_registered_and_exact():
    assert "relative_phase_toffoli" in list_stage_plugins("init")
    qc = pair_with_safe_middle()
    default = generate_preset_pass_manager(optimization_level=3, basis_gates=BASIS, seed_transpiler=1)
    plugin = generate_preset_pass_manager(
        optimization_level=3, basis_gates=BASIS, seed_transpiler=1, init_method="relative_phase_toffoli"
    )
    out_default, out_plugin = default.run(qc), plugin.run(qc)
    assert Operator(out_plugin).equiv(Operator(qc))
    assert two_qubit_count(out_plugin) <= two_qubit_count(out_default)
