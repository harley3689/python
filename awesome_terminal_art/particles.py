from __future__ import annotations

import curses
import math
import random
import time
from dataclasses import dataclass


@dataclass
class Particle:
	x: float
	y: float
	vx: float
	vy: float
	char: str


def _clamp(value: float, lo: float, hi: float) -> float:
	return max(lo, min(hi, value))


def _init_particles(n: int, width: int, height: int) -> list[Particle]:
	chars = [".", ",", "*", "+", ":", "·"]
	particles: list[Particle] = []
	for _ in range(n):
		x = random.random() * (width - 1)
		y = random.random() * (height - 1)
		speed = 0.4 + random.random() * 1.2
		direction = random.random() * math.tau
		vx = math.cos(direction) * speed
		vy = math.sin(direction) * speed * 0.5
		particles.append(Particle(x=x, y=y, vx=vx, vy=vy, char=random.choice(chars)))
	return particles


def _update(p: Particle, width: int, height: int, dt: float) -> None:
	p.x += p.vx * dt
	p.y += p.vy * dt
	# Bounce with damping
	if p.x < 0:
		p.x = 0
		p.vx = abs(p.vx) * 0.98
	elif p.x >= width - 1:
		p.x = width - 2
		p.vx = -abs(p.vx) * 0.98
	if p.y < 0:
		p.y = 0
		p.vy = abs(p.vy) * 0.98
	elif p.y >= height - 1:
		p.y = height - 2
		p.vy = -abs(p.vy) * 0.98


def _fade_trails(stdscr, factor: float) -> None:
	height, width = stdscr.getmaxyx()
	shade = int(_clamp(10 * factor, 0, 9))
	for y in range(height):
		try:
			stdscr.addstr(y, 0, " " * (width - 1), curses.color_pair(0))
		except curses.error:
			pass


def run_particles(*, num_particles: int, fps: int, duration_seconds: int, trail: bool) -> None:
	def _inner(stdscr) -> None:
		curses.curs_set(0)
		stdscr.nodelay(True)
		stdscr.timeout(0)

		start_time = time.time()
		last_time = start_time
		interval = 1.0 / max(1, fps)

		height, width = stdscr.getmaxyx()
		particles = _init_particles(num_particles, width, height)

		while True:
			now = time.time()
			dt = now - last_time
			if dt < interval:
				time.sleep(interval - dt)
				now = time.time()
				dt = now - last_time
			last_time = now

			ch = stdscr.getch()
			if ch in (ord("q"), ord("Q")):
				break
			if duration_seconds > 0 and now - start_time >= duration_seconds:
				break

			# Window may have been resized
			height, width = stdscr.getmaxyx()

			if not trail:
				stdscr.erase()
			else:
				# Faint fade
				stdscr.attrset(curses.A_DIM)
				try:
					stdscr.addstr(0, 0, "")
				except curses.error:
					pass
				stdscr.attrset(0)

			for p in particles:
				_update(p, width, height, dt * 60.0)
				x = int(p.x)
				y = int(p.y)
				if 0 <= x < width - 1 and 0 <= y < height:
					try:
						stdscr.addch(y, x, p.char)
					except curses.error:
						pass

			stdscr.refresh()

	curses.wrapper(_inner)

