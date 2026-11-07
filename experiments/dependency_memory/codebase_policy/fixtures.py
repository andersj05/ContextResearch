"""Complete authored populations, not sampled coding tasks."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from pathlib import Path


@dataclass(frozen=True)
class Family:
    name: str
    bits: int
    routed: bool
    leaves: tuple[str, ...]
    description: str
    entry: str = 'app.py:required_value'

    def worlds(self):
        for route in range(4 if self.routed else 1):
            for values in product(range(2), repeat=self.bits):
                label = values[route] if self.routed else (
                    values[0] ^ values[1] if self.name == 'parity' else values[0])
                yield {'id': f'w{route}{"".join(map(str, values))}',
                       'route': route, 'bits': list(values), 'label': label}

    def weight(self, world, prior):
        if prior == 'uniform':
            return Fraction(1, (4 if self.routed else 1) * 2 ** self.bits)
        if prior != 'skewed':
            raise ValueError(prior)
        value = Fraction(7 if world['route'] == 0 else 1, 10) if self.routed else Fraction(1)
        for bit in world['bits']:
            value *= Fraction(1 if bit else 7, 8)
        return value

    def actions(self):
        actions = {f'entry_d{depth}': {'selectors': [self.entry], 'depth': depth}
                   for depth in (0, 1, 2)}
        actions.update({f'leaf_{i}': {'selectors': [leaf], 'depth': 0}
                        for i, leaf in enumerate(self.leaves)})
        actions['bundle'] = {'selectors': list(self.leaves), 'depth': 0}
        return actions

    def sources(self, world):
        bits = world['bits']
        files = {}
        if self.name == 'route':
            files['routing.py'] = (
                'def selected_route():\n'
                '    """Return the configured backend index."""\n'
                f'    return {world["route"]}\n')
            for i, bit in enumerate(bits):
                files[f'backend_{i}.py'] = (
                    f'def configured_value_{i}():\n'
                    f'    """Return backend {i}\'s configured batch limit."""\n'
                    f'    return {10 + 10 * bit}\n')
            files['app.py'] = ('from routing import selected_route\n' + ''.join(
                f'from backend_{i} import configured_value_{i}\n' for i in range(4)) +
                '\ndef required_value():\n'
                '    route = selected_route()\n' + ''.join(
                f'    if route == {i}:\n        return configured_value_{i}()\n' for i in range(3)) +
                '    return configured_value_3()\n')
        elif self.name == 'parity':
            for name, bit in zip(('wire', 'peer'), bits):
                files[f'{name}.py'] = (f'def {name}_polarity():\n'
                    f'    """Return the {name} endpoint polarity, zero or one."""\n'
                    f'    return {bit}\n')
            files['app.py'] = ('from wire import wire_polarity\n'
                'from peer import peer_polarity\n\ndef required_value(bit):\n'
                '    return bit ^ wire_polarity() ^ peer_polarity()\n')
        else:
            files['app.py'] = ('def required_value():\n'
                '    """Return the required feature setting."""\n'
                f'    return {bits[0]}\n')
            files['unrelated.py'] = ('def diagnostics_enabled():\n'
                '    """This independent setting does not affect the requested repair."""\n'
                f'    return {bits[1]}\n')
        argument = 'bit' if self.name == 'parity' else ''
        files['solution.py'] = (f'def repaired_value({argument}):\n'
            '    """Implement the required behavior for this checkout."""\n'
            '    return None\n')
        return files

    def materialize(self, root, world):
        root = Path(root)
        root.mkdir(parents=True, exist_ok=True)
        for name, source in self.sources(world).items():
            path = root / name
            if path.exists() and path.read_bytes() != source.encode():
                raise ValueError(f'Refusing to overwrite changed fixture: {path}')
            if not path.exists():
                path.write_text(source, encoding='utf-8', newline='\n')


FAMILIES = (
    Family('route', 4, True, ('routing.py:selected_route',) + tuple(
        f'backend_{i}.py:configured_value_{i}' for i in range(4)),
        'Choose the batch limit used by the configured backend.'),
    Family('parity', 2, False, ('wire.py:wire_polarity', 'peer.py:peer_polarity'),
        'Choose whether to invert a bit to match both endpoint polarities.'),
    Family('local', 2, False, ('app.py:required_value',),
        'Return the local setting; an unrelated setting varies independently.'),
)
