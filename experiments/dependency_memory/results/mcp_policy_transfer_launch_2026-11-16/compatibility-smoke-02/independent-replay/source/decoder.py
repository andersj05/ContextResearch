from normalization import normalize_token

def decode_switch(value):
    """Return a boolean for on/off, accepting whitespace and case variants."""
    token = normalize_token(value)
    if token == "on":
        return True
    if token == "off":
        return False
    raise ValueError("unknown switch token")
