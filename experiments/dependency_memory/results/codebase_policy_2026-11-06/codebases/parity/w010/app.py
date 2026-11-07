from wire import wire_polarity
from peer import peer_polarity

def required_value(bit):
    return bit ^ wire_polarity() ^ peer_polarity()
