import argparse
import shutil
import sys

from .mandelbrot import render_mandelbrot
from .particles import run_particles


def _positive_int(text: str) -> int:
	value = int(text)
	if value <= 0:
		raise argparse.ArgumentTypeError("value must be positive")
	return value


def _float(text: str) -> float:
	return float(text)


def run_cli(argv: list[str] | None = None) -> None:
	parser = argparse.ArgumentParser(
		description="Awesome Terminal Art: Mandelbrot and ASCII particles",
	)
	subparsers = parser.add_subparsers(dest="command", required=False)

	# Mandelbrot
	mandel = subparsers.add_parser("mandelbrot", help="Render the Mandelbrot set")
	mandel.add_argument("--iterations", "-i", type=_positive_int, default=150, help="Max iterations")
	mandel.add_argument("--palette", "-p", type=str, default="plasma", help="Color palette name")
	mandel.add_argument("--center-x", type=_float, default=-0.75, help="Center X coordinate")
	mandel.add_argument("--center-y", type=_float, default=0.0, help="Center Y coordinate")
	mandel.add_argument("--scale", "-s", type=_float, default=3.0, help="View scale (width in complex plane)")
	mandel.add_argument("--supersample", type=_positive_int, default=1, help="Supersampling factor (1-3)")

	# Particles
	parts = subparsers.add_parser("particles", help="Run ASCII particle animation")
	parts.add_argument("--num-particles", "-n", type=_positive_int, default=120, help="Number of particles")
	parts.add_argument("--fps", type=_positive_int, default=45, help="Target frames per second")
	parts.add_argument("--duration", "-d", type=_positive_int, default=0, help="Duration in seconds (0 = run until 'q')")
	parts.add_argument("--trail", action="store_true", help="Enable fading trails")

	# Default command: show help with terminal size info
	args = parser.parse_args(argv)

	if args.command is None:
		columns, rows = shutil.get_terminal_size(fallback=(80, 24))
		print(f"Awesome Terminal Art — {columns}x{rows}")
		print("Use one of the subcommands:\n  mandelbrot\n  particles\n\nTip: python -m awesome_terminal_art --help")
		parser.exit(0)

	if args.command == "mandelbrot":
		columns, rows = shutil.get_terminal_size(fallback=(80, 24))
		# Using half-height blocks means effective rows double for vertical resolution
		output_rows = rows - 1
		try:
			render_mandelbrot(
				width=columns,
				height=output_rows,
				max_iterations=args.iterations,
				palette_name=args.palette,
				center_x=args.center_x,
				center_y=args.center_y,
				scale=args.scale,
				supersample=args.supersample,
			)
		except KeyboardInterrupt:
			pass
		return

	if args.command == "particles":
		try:
			run_particles(
				num_particles=args.num_particles,
				fps=args.fps,
				duration_seconds=args.duration,
				trail=args.trail,
			)
		except KeyboardInterrupt:
			# Curses will restore the screen on exit
			pass
		return

	print("Unknown command", file=sys.stderr)
	sys.exit(2)

