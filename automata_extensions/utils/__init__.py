"""Utilities shared by the extensions."""

from .patches import is_cached_method_patched, patch_cached_method

__all__ = ["is_cached_method_patched", "patch_cached_method"]
