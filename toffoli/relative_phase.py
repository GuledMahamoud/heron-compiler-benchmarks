"""The pass now lives in the relative-phase-toffoli package (relative-phase-toffoli/ in this repository).

This module is kept so the old import path keeps working:

    from toffoli.relative_phase import relative_phase_rewrite, RelativePhaseToffoliPairs
"""
try:
    from relative_phase_toffoli.core import (  # installed package
        MAX_CHECK_QUBITS, SELF_CHECK_OK, RelativePhaseToffoliPairs, emit_relative_toffoli, flatten,
        is_block_diagonal, relative_phase_rewrite,
    )
except ImportError:  # running from a checkout without installing
    import pathlib
    import sys

    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "relative-phase-toffoli" / "src"))
    from relative_phase_toffoli.core import (  # noqa: E402
        MAX_CHECK_QUBITS, SELF_CHECK_OK, RelativePhaseToffoliPairs, emit_relative_toffoli, flatten,
        is_block_diagonal, relative_phase_rewrite,
    )

__all__ = [
    "MAX_CHECK_QUBITS", "SELF_CHECK_OK", "RelativePhaseToffoliPairs", "emit_relative_toffoli", "flatten",
    "is_block_diagonal", "relative_phase_rewrite",
]
