"""Prospective admission rule. Inputs exist before the handoff request."""

MIN_OBSERVED_NS = 2_000_000


def retain(elapsed_ns: int) -> bool:
    """Pay to retain a result if its previous warm execution took at least 2 ms."""
    return elapsed_ns >= MIN_OBSERVED_NS
