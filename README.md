## CoolCLI

Super-charged Python CLI with ASCII art, todos, notes, and a Flask dashboard.

### Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m coolcli --help
```

### Features

- ASCII art rendering with colors and fonts
- Todo management backed by JSON storage
- Notes management backed by Markdown files
- Simple Flask dashboard to view todos and notes

### Examples

```bash
# ASCII art
python -m coolcli art show "Hello, world!" --font slant --color magenta

# Todos
python -m coolcli todo add "Ship v1"
python -m coolcli todo list --pending
python -m coolcli todo done 1

# Notes
python -m coolcli notes new "Release plan" --content "- tasks..."
python -m coolcli notes list
python -m coolcli notes show release-plan

# Dashboard
python -m coolcli serve --host 0.0.0.0 --port 8765
```

Data is stored under your user data directory (XDG on Linux), e.g. `~/.local/share/coolcli`.
