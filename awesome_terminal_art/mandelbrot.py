from __future__ import annotations

import math
import os
import shutil
import sys
from typing import Iterable, Tuple


def _supports_truecolor() -> bool:
	# Common environment flags for truecolor support
	if os.environ.get("COLORTERM", "").lower() in {"truecolor", "24bit"}:
		return True
	# Fallback check: many modern terminals support it regardless
	# but we avoid assuming truecolor if TERM is very basic
	term = os.environ.get("TERM", "")
	if "256color" in term or term.startswith("xterm") or term.startswith("screen"):
		return True
	return False


def _clamp(value: float, min_value: float = 0.0, max_value: float = 1.0) -> float:
	return max(min_value, min(max_value, value))


def _lerp(a: float, b: float, t: float) -> float:
	return a + (b - a) * t


def _hsv_to_rgb(h: float, s: float, v: float) -> Tuple[int, int, int]:
	h = h % 1.0
	i = int(h * 6)
	f = h * 6 - i
	p = v * (1 - s)
	q = v * (1 - f * s)
	t = v * (1 - (1 - f) * s)
	i_mod = i % 6
	if i_mod == 0:
		r, g, b = v, t, p
	elif i_mod == 1:
		r, g, b = q, v, p
	elif i_mod == 2:
		r, g, b = p, v, t
	elif i_mod == 3:
		r, g, b = p, q, v
	elif i_mod == 4:
		r, g, b = t, p, v
	else:
		r, g, b = v, p, q
	return int(r * 255), int(g * 255), int(b * 255)


def _palette_color(t: float, palette_name: str) -> Tuple[int, int, int]:
	# All palettes are continuous in [0,1]
	tp = _clamp(t)
	if palette_name == "rainbow":
		return _hsv_to_rgb(tp, 1.0, 1.0)
	# Perceptual palettes via HSV approximations
	if palette_name == "plasma":
		return _hsv_to_rgb(0.75 - 0.75 * tp, 1.0, _lerp(0.2, 1.0, tp))
	if palette_name == "viridis":
		return _hsv_to_rgb(0.7 - 0.6 * tp, 0.9, _lerp(0.4, 1.0, tp))
	if palette_name == "magma":
		return _hsv_to_rgb(0.9 - 0.9 * tp, 1.0, _lerp(0.1, 1.0, math.sqrt(tp)))
	if palette_name == "inferno":
		return _hsv_to_rgb(0.08 + 0.9 * (1 - tp), 1.0, _lerp(0.1, 1.0, tp))
	# Default
	return _hsv_to_rgb(0.75 - 0.75 * tp, 1.0, _lerp(0.2, 1.0, tp))


def _ansi_truecolor_fg(r: int, g: int, b: int) -> str:
	return f"\x1b[38;2;{r};{g};{b}m"


def _ansi_reset() -> str:
	return "\x1b[0m"


def _ansi_256_from_rgb(r: int, g: int, b: int) -> int:
	# Map RGB to 6x6x6 cube (16..231) or grayscale (232..255)
	# Simple nearest mapping
	def to_6(x: int) -> int:
		return 0 if x < 48 else 1 if x < 114 else (x - 35) // 40
	r6, g6, b6 = to_6(r), to_6(g), to_6(b)
	cube_index = 16 + 36 * r6 + 6 * g6 + b6
	return cube_index


def _ansi_256_fg(code: int) -> str:
	return f"\x1b[38;5;{code}m"


def _smooth_iterations(cx: float, cy: float, max_iter: int) -> float:
	x = 0.0
	y = 0.0
	iteration = 0
	for iteration in range(max_iter):
		x2 = x * x
		y2 = y * y
		if x2 + y2 > 4.0:
			break
		y = 2.0 * x * y + cy
		x = x2 - y2 + cx
	if iteration == max_iter - 1:
		return float(max_iter)
	# Continuous (smooth) coloring
	modulus = math.sqrt(x * x + y * y)
	if modulus == 0:
		return float(iteration)
	
	mu = iteration + 1 - math.log(math.log(modulus, 2), 2)
	return mu


def render_mandelbrot(
	*,
	width: int,
	height: int,
	max_iterations: int,
	palette_name: str,
	center_x: float,
	center_y: float,
	scale: float,
	supersample: int = 1,
) -> None:
	columns, rows = shutil.get_terminal_size(fallback=(80, 24))
	use_truecolor = _supports_truecolor()

	# Adjust height because we will use half-blocks to approximate square pixels
	# Each terminal row displays two vertical samples using "▀" where foreground is top half, background is bottom
	block_char = "▀"
	ansi_bg_true = "\x1b[48;2;{r};{g};{b}m"
	ansi_bg_256 = "\x1b[48;5;{code}m"

	# Supersample per half cell to reduce aliasing
	ss = max(1, min(3, supersample))

	# Compute complex plane bounds from center and scale
	aspect = width / max(1, height)
	view_width = scale
	view_height = scale * (height / width) * 0.5  # compensate for half-block vertical pixels
	x_min = center_x - view_width / 2
	x_max = center_x + view_width / 2
	y_min = center_y - view_height / 2
	y_max = center_y + view_height / 2

	# Precompute color function
	def colorize(value: float) -> Tuple[int, int, int]:
		norm = value / max(1.0, float(max_iterations))
		return _palette_color(norm, palette_name)

	lines: list[str] = []
	for row in range(0, height, 2):
		upper_colors: list[Tuple[int, int, int]] = []
		lower_colors: list[Tuple[int, int, int]] = []
		for col in range(width):
			# Sample two vertical positions for half blocks
			samples_upper = []
			samples_lower = []
			for sy in range(ss):
				for sx in range(ss):
					ux = (col + (sx + 0.5) / ss) / width
					uy = (row + (sy + 0.5) / ss) / height
					lx = ux
					ly = ((row + 1) + (sy + 0.5) / ss) / height
					cx_upper = _lerp(x_min, x_max, ux)
					cy_upper = _lerp(y_min, y_max, uy)
					cx_lower = _lerp(x_min, x_max, lx)
					cy_lower = _lerp(y_min, y_max, ly)
					samples_upper.append(_smooth_iterations(cx_upper, cy_upper, max_iterations))
					samples_lower.append(_smooth_iterations(cx_lower, cy_lower, max_iterations))
			val_upper = sum(samples_upper) / len(samples_upper)
			val_lower = sum(samples_lower) / len(samples_lower)
			upper_colors.append(colorize(val_upper))
			lower_colors.append(colorize(val_lower))

		# Emit line using foreground for upper and background for lower
		builder: list[str] = []
		for (ur, ug, ub), (lr, lg, lb) in zip(upper_colors, lower_colors):
			if use_truecolor:
				builder.append(ansi_bg_true.format(r=lr, g=lg, b=lb))
				builder.append(_ansi_truecolor_fg(ur, ug, ub))
			else:
				builder.append(ansi_bg_256.format(code=_ansi_256_from_rgb(lr, lg, lb)))
				builder.append(_ansi_256_fg(_ansi_256_from_rgb(ur, ug, ub)))
			builder.append(block_char)
		builder.append(_ansi_reset())
		lines.append("".join(builder))

	# Write all lines at once for speed
	stdout_write = sys.stdout.write
	stdout_write("\x1b[?25l")  # hide cursor
	try:
		for line in lines:
			stdout_write(line)
			stdout_write("\n")
	finally:
		stdout_write(_ansi_reset())
		stdout_write("\x1b[?25h")  # show cursor
		sys.stdout.flush()

