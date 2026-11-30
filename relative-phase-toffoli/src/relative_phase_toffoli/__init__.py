"""Replace compute/uncompute Toffoli pairs with 3-CNOT relative-phase Toffolis when it is safe."""
from .core import (
    SELF_CHECK_OK,
    RelativePhaseToffoliPairs,
    emit_relative_toffoli,
    is_block_diagonal,
    relative_phase_rewrite,
)

__all__ = [
    "SELF_CHECK_OK",
    "RelativePhaseToffoliPairs",
    "emit_relative_toffoli",
    "is_block_diagonal",
    "relative_phase_rewrite",
]
__version__ = "0.1.0"
