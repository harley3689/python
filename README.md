## Awesome Terminal Art

Create beautiful visuals right in your terminal:

- Mandelbrot set renderer with smooth ANSI colors
- ASCII particle animation using curses

### Quick start

```bash
python -m awesome_terminal_art --help
```

Run the Mandelbrot renderer:

```bash
python -m awesome_terminal_art mandelbrot --iterations 200 --palette plasma
```

Run the particle animation:

```bash
python -m awesome_terminal_art particles --num-particles 180 --fps 60 --duration 20
```

Press `q` to quit the animation.

### Features

- Adaptive to terminal size
- True-color gradient palettes (falls back to 256-color terminals)
- Efficient rendering with careful ANSI usage
- No external dependencies (pure Python standard library)

### Palettes

Available palettes: `plasma`, `viridis`, `magma`, `inferno`, `rainbow`.

### Notes

- For best results, use a modern terminal with 24-bit color support.
- The Mandelbrot uses rectangular pixel aspect compensation to look correct in terminals.

