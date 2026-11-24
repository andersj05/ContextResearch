# The reporter explicitly requests the same default in every declaration order.
from itertools import permutations

import click
from click.testing import CliRunner

for order in permutations(("red", "green", "blue")):
    def choose(color):
        click.echo(color)

    for color in order:
        options = {"default": True} if color == "green" else {}
        choose = click.option("--" + color, "color", flag_value=color, **options)(choose)
    result = CliRunner().invoke(click.command()(choose), [])
    assert (result.exit_code, result.output) == (0, "green\n")
