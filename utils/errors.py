"""Application-specific errors exposed by service integrations."""


class SECClientError(RuntimeError):
    """Raised when the SEC Company Facts API cannot provide usable data."""
