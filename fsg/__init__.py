"""false-success-guard: a success claim needs an independent effect."""

from .core import EXIT_FAIL, EXIT_PASS, EXIT_UNVERIFIED, EXIT_USAGE, Verdict, evaluate

__version__ = "1.0.0"
__all__ = [
    "evaluate",
    "Verdict",
    "EXIT_PASS",
    "EXIT_FAIL",
    "EXIT_UNVERIFIED",
    "EXIT_USAGE",
]