"""Mixins of the DFA level."""

from .completeness import CompletenessMixin
from .complement import ComplementMixin
from .minimization import MinimizationMixin
from .product import ProductMixin
from .difference import DifferenceMixin
from .union import UnionMixin
from .inclusion import InclusionMixin
from .isomorphism import IsomorphismMixin
from .syntactic_monoid import SyntacticMonoidMixin
from .residual import ResidualMixin
from .prefix import PrefixMixin
from .execution import ExecutionMixin
from .animation import AnimationMixin
from .quotient_dfa import QuotientDFAMixin

__all__ = [
    "CompletenessMixin",
    "ComplementMixin",
    "MinimizationMixin",
    "ProductMixin",
    "DifferenceMixin",
    "UnionMixin",
    "InclusionMixin",
    "IsomorphismMixin",
    "SyntacticMonoidMixin",
    "ResidualMixin",
    "PrefixMixin",
    "ExecutionMixin",
    "AnimationMixin",
    "QuotientDFAMixin",
]
