def normalize_token(value):
    """Normalize a string token, rejecting nonstrings."""
    if not isinstance(value, str):
        raise TypeError("token must be a string")
    return value.strip().casefold()
