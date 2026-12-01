"""Qiskit init-stage plugin: run the relative-phase Toffoli pass, then Qiskit's default init stage.

The pass has to see Toffoli gates, and Qiskit's default init stage breaks gates of three or more qubits
into smaller ones. So this plugin puts the pass first and then runs the default init stage unchanged:

    from qiskit.transpiler import generate_preset_pass_manager
    pm = generate_preset_pass_manager(optimization_level=3, backend=backend,
                                      init_method="relative_phase_toffoli")
"""
from __future__ import annotations

from qiskit.transpiler import PassManager
from qiskit.transpiler.preset_passmanagers.builtin_plugins import DefaultInitPassManager
from qiskit.transpiler.preset_passmanagers.plugin import PassManagerStagePlugin

from .core import RelativePhaseToffoliPairs


class RelativePhaseToffoliInit(PassManagerStagePlugin):
    """Init stage: RelativePhaseToffoliPairs followed by Qiskit's default init passes."""

    def pass_manager(self, pass_manager_config, optimization_level=None) -> PassManager:
        default = DefaultInitPassManager().pass_manager(pass_manager_config, optimization_level)
        return PassManager([RelativePhaseToffoliPairs()]) + default
