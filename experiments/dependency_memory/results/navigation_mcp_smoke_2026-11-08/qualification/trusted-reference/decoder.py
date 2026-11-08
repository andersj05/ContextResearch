from normalization import normalize_token

def decode_switch(value):
    """Return a boolean for on/off, accepting whitespace and case variants."""
    if not isinstance(value, str):
        raise TypeError("token must be a string")
    value = normalize_token(value)
    if value == "on":
        return True
    if value == "off":
        return False
    raise ValueError("unknown switch token")
