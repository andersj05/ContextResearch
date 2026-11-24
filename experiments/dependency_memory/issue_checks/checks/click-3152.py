# The documented optional value can also be supplied or omitted entirely.
import click
from click.testing import CliRunner

@click.command()
@click.option("--name", is_flag=False, flag_value="Flag", default="Default")
def hello(name):
    click.echo(name)

for arguments, expected in (([], "Default"), (["--name", "Given"], "Given")):
    result = CliRunner().invoke(hello, arguments)
    assert (result.exit_code, result.output) == (0, expected + "\n")
