import click
from rich.console import Console
from rich.table import Table
from ..core.router import router
from ..core import plugins as plugin_core

# Import and register built-in plugins
import supercool.plugins as _builtin_plugins  # noqa: F401

console = Console()


@click.group()
def app():
    """SuperCool CLI.

    Use subcommands or run with --help.
    """
    pass


@app.command()
@click.argument('plugin')
@click.option('--param', '-p', multiple=True, help="key=value pairs")
def run(plugin: str, param):
    """Run a plugin by name."""
    params = {}
    for p in param:
        if '=' in p:
            k, v = p.split('=', 1)
            params[k] = v
    try:
        result = plugin_core.call(plugin, params)
        console.print(result)
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")


@app.command(name='list')
def list_plugins():
    """List available plugins."""
    table = Table(title="Plugins")
    table.add_column("name")
    for name in sorted(plugin_core.REGISTRY.keys()):
        table.add_row(name)
    console.print(table)
