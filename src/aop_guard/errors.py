"""Custom domain exceptions for AOP consolidation hierarchy guard."""

from __future__ import annotations


class AOPGuardError(Exception):
    """Base exception for AOP consolidation guard failures."""


class PolicyConfigError(AOPGuardError):
    """Raised when policy configuration or FX rates are invalid."""


class HierarchyDataError(AOPGuardError):
    """Raised when hierarchy or entity submission inputs are malformed."""
