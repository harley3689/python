from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import typer
from rich.console import Console
from rich.table import Table

from . import __version__
from .storage import get_todos_file


console = Console()
app = typer.Typer(help="CoolCLI: art, todos, notes and dashboard")


# ------------- Utils -------------


def _now_iso() -> str:
    return datetime.utcnow().isoformat(timespec="seconds") + "Z"


# ------------- Todos -------------


@dataclass
class Todo:
    id: int
    title: str
    done: bool = False
    created_at: str = ""
    done_at: Optional[str] = None


def _read_todos(path: Path) -> List[Todo]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    todos: List[Todo] = []
    for item in data:
        todos.append(
            Todo(
                id=int(item["id"]),
                title=str(item["title"]),
                done=bool(item.get("done", False)),
                created_at=str(item.get("created_at", "")),
                done_at=item.get("done_at"),
            )
        )
    return todos


def _write_todos(path: Path, todos: List[Todo]) -> None:
    payload = [asdict(t) for t in todos]
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


todos_app = typer.Typer(help="Manage todos")
app.add_typer(todos_app, name="todo")


@todos_app.command("add")
def todo_add(title: List[str] = typer.Argument(..., help="Todo title words")) -> None:
    path = get_todos_file()
    todos = _read_todos(path)
    next_id = (max((t.id for t in todos), default=0) + 1)
    new_todo = Todo(id=next_id, title=" ".join(title), done=False, created_at=_now_iso())
    todos.append(new_todo)
    _write_todos(path, todos)
    console.print(f"[green]Added[/] #{new_todo.id}: {new_todo.title}")


@todos_app.command("list")
def todo_list(pending: bool = typer.Option(False, help="Only show pending"), done: bool = typer.Option(False, help="Only show done")) -> None:
    path = get_todos_file()
    todos = _read_todos(path)
    if pending and done:
        typer.echo("Use either --pending or --done, not both.")
        raise typer.Exit(code=1)
    if pending:
        todos = [t for t in todos if not t.done]
    if done:
        todos = [t for t in todos if t.done]
    table = Table(title=f"Todos ({len(todos)})")
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Status")
    table.add_column("Created")
    table.add_column("Done at")
    for t in todos:
        table.add_row(str(t.id), t.title, "✅" if t.done else "⏳", t.created_at, t.done_at or "-")
    console.print(table)


@todos_app.command("done")
def todo_done(todo_id: int = typer.Argument(..., help="Todo ID")) -> None:
    path = get_todos_file()
    todos = _read_todos(path)
    for t in todos:
        if t.id == todo_id:
            if t.done:
                console.print(f"[yellow]Already done[/]: #{t.id}")
                return
            t.done = True
            t.done_at = _now_iso()
            _write_todos(path, todos)
            console.print(f"[green]Completed[/] #{t.id}: {t.title}")
            return
    console.print(f"[red]Not found[/]: #{todo_id}")


# ------------- ASCII Art -------------

from pyfiglet import Figlet
from rich import box
from rich.panel import Panel

art_app = typer.Typer(help="ASCII art rendering")
app.add_typer(art_app, name="art")


@art_app.command("show")
def art_show(
    text: List[str] = typer.Argument(..., help="Text to render"),
    font: str = typer.Option("standard", help="pyfiglet font name"),
    color: str = typer.Option("cyan", help="Rich color name"),
) -> None:
    render_text = " ".join(text)
    fig = Figlet(font=font)
    ascii_art = fig.renderText(render_text)
    console.print(
        Panel.fit(
            f"[bold {color}]" + ascii_art + "[/]",
            title=f"{font}",
            box=box.ROUNDED,
        )
    )


# ------------- Notes -------------

from .storage import get_notes_dir
import re

notes_app = typer.Typer(help="Manage notes")
app.add_typer(notes_app, name="notes")


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9\- ]+", "", text).strip().lower().replace(" ", "-")
    return re.sub(r"-+", "-", slug)


@notes_app.command("new")
def notes_new(
    title: List[str] = typer.Argument(..., help="Note title"),
    content: Optional[str] = typer.Option(None, "--content", "-c", help="Initial content"),
) -> None:
    notes_dir = get_notes_dir()
    full_title = " ".join(title)
    slug = _slugify(full_title)
    path = notes_dir / f"{slug}.md"
    if path.exists():
        console.print(f"[yellow]Exists[/]: {path.name}")
        raise typer.Exit(code=1)
    body = f"# {full_title}\n\n" + (content or "") + "\n"
    path.write_text(body, encoding="utf-8")
    console.print(f"[green]Created[/]: {path.name}")


@notes_app.command("list")
def notes_list() -> None:
    notes_dir = get_notes_dir()
    files = sorted(notes_dir.glob("*.md"))
    table = Table(title=f"Notes ({len(files)})")
    table.add_column("Slug")
    table.add_column("Title")
    for f in files:
        slug = f.stem
        first_line = f.read_text(encoding="utf-8").splitlines()[0] if f.exists() else slug
        title = first_line.lstrip("# ") if first_line.startswith("# ") else slug
        table.add_row(slug, title)
    console.print(table)


@notes_app.command("show")
def notes_show(slug: str = typer.Argument(..., help="Note slug")) -> None:
    notes_dir = get_notes_dir()
    path = notes_dir / f"{slug}.md"
    if not path.exists():
        console.print(f"[red]Not found[/]: {slug}")
        raise typer.Exit(code=1)
    console.rule(f"{slug}")
    console.print(path.read_text(encoding="utf-8"))


# ------------- Serve (Flask) -------------

from flask import Flask, jsonify, send_from_directory


def _create_app() -> Flask:
    app_flask = Flask(__name__)

    @app_flask.get("/api/todos")
    def api_todos() -> tuple[list[dict], int]:
        path = get_todos_file()
        todos = _read_todos(path)
        return [asdict(t) for t in todos], 200

    @app_flask.get("/api/notes")
    def api_notes() -> tuple[list[dict], int]:
        notes_dir = get_notes_dir()
        files = sorted(notes_dir.glob("*.md"))
        data = []
        for f in files:
            first_line = f.read_text(encoding="utf-8").splitlines()[:1]
            title = first_line[0].lstrip("# ") if first_line else f.stem
            data.append({"slug": f.stem, "title": title})
        return data, 200

    @app_flask.get("/")
    def root() -> str:
        return (
            "<html><head><title>CoolCLI</title>"
            "<style>body{font-family:ui-sans-serif,system-ui;padding:24px;max-width:840px;margin:auto}"
            "h1{font-size:28px} code{background:#111;color:#0f0;padding:2px 6px;border-radius:4px}"
            "table{border-collapse:collapse;width:100%} td,th{border:1px solid #ddd;padding:8px}"
            "th{background:#f5f5f5;text-align:left} .muted{color:#666}"
            "</style></head><body>"
            "<h1>CoolCLI Dashboard</h1>"
            "<p class='muted'>Use <code>python -m coolcli</code> to manage data.</p>"
            "<div id='app'></div>"
            "<script>"
            "async function load(){"
            "const [todosRes, notesRes] = await Promise.all([fetch('/api/todos'), fetch('/api/notes')]);"
            "const todos = await todosRes.json(); const notes = await notesRes.json();"
            "document.getElementById('app').innerHTML = `"
            "<h2>Todos</h2>"
            "<table><thead><tr><th>ID</th><th>Title</th><th>Status</th></tr></thead><tbody>"
            "${todos.map(t=>`<tr><td>${t.id}</td><td>${t.title}</td><td>${t.done?'✅':'⏳'}</td></tr>`).join('')}"
            "</tbody></table>"
            "<h2>Notes</h2>"
            "<ul>"
            "${notes.map(n=>`<li>${n.title} <span class='muted'>(/${n.slug})</span></li>`).join('')}"
            "</ul>"`"
            ";} load();"
            "</script></body></html>"
        )

    return app_flask


@app.command("serve")
def serve(host: str = typer.Option("127.0.0.1", help="Bind host"), port: int = typer.Option(8765, help="Bind port")) -> None:
    app_flask = _create_app()
    app_flask.run(host=host, port=port, debug=False)


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is None:
        typer.echo(f"CoolCLI v{__version__}. Use --help for commands.")
