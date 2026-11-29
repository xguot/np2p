"""Exact binary integer programming research framework."""

__version__ = "0.1.0"

from .model import (CandidateResult, Formulation, IPInstance, LPInstance)
from .candidates import (CandidateAlgorithm, get_candidate, list_candidates,
                         register)

__all__ = [
    "CandidateAlgorithm",
    "CandidateResult",
    "Formulation",
    "IPInstance",
    "LPInstance",
    "get_candidate",
    "list_candidates",
    "register",
]
