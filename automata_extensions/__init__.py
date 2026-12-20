"""automata_extensions: pedagogical extensions of automata-lib 9.2.0."""

from .utils.patches import patch_cached_method

# Must run before any automaton method is called (see utils/patches.py).
patch_cached_method()

from . import algebra, fa, grammar, pda, regex, tm  # noqa: E402,F401

__version__ = "0.1.0"
__all__ = ["algebra", "fa", "grammar", "pda", "regex", "tm"]
