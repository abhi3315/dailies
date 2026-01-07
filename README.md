# Dailies

A terminal-based habit tracker with an interactive TUI.

## Installation

```bash
# Install in development mode
pip install -e .

# Or install dependencies directly
pip install textual pydantic
```

## Usage

```bash
# Run the app
dailies

# Or run as a module
python -m dailies
```

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `↑` / `↓` or `j` / `k` | Navigate habits |
| `Space` or `Enter` | Toggle completion |
| `a` | Add new habit |
| `d` | Delete habit |
| `c` | View calendar |
| `?` | Show help |
| `q` | Quit |

## Data Storage

Your habits are stored in `~/.dailies/data.json`. A backup is automatically created at `~/.dailies/data.json.bak` before each save.

## Features

- Unlimited habits (no restrictions)
- Streak tracking with fire emoji
- Calendar view with completion history
- Statistics: current streak, best streak, 30-day completion rate
- Dark mode (automatic, based on terminal)
- Keyboard-driven interface
- Atomic saves with automatic backup

## License

MIT
