# Check the other explicit value of the color switch on the same styled output.
import click
from click.testing import CliRunner

@click.command()
def cli():
    click.echo(click.style("hello", fg="red"))

result = CliRunner().invoke(cli, color=False)
assert (result.exit_code, result.output) == (0, "hello\n")
