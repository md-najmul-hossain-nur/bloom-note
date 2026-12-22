from __future__ import annotations

import argparse
import math
import multiprocessing
import os
import sys
import time
from collections import deque
from pathlib import Path

import numpy as np
import pygame


WIDTH, HEIGHT = 1080, 1920
VIDEO_SCALE = 4 / 3
FPS = 30
VIDEO_FOLDER = "video"
INTRO_SECONDS = 4.0
LOOP_SECONDS = 11.0
BACKGROUND = (0, 0, 0)
SEED = 7
VIEW_WIDTH = 1.0
WORKERS = max(1, min(6, (os.cpu_count() or 2) - 2))

RISE_STAGGER, RISE_SECONDS = 0.55, 1.75
BLOOM_TIMES, BLOOM_SECONDS = (1.35, 2.35), 1.35
KNOT_TIMES, LOOP_TIMES, TAIL_TIMES = (2.15, 2.5), (2.3, 3.2), (2.55, 3.75)
LEAF_TIMES = (0.9, 2.2)
SPARKLE_TIMES = (2.5, 3.8)
SEED_LIGHT = 2.6
FLIGHT_STAGGER, FLIGHT_SECONDS = 0.55, 1.05
FLIGHT_REACH, FLIGHT_RISE, FLIGHT_SPIN = (70.0, 230.0), (60.0, 250.0), 2.6
LANDING_LIGHT = 0.9

DUSK_TIMES, DAWN_TIMES = (0.30, 0.46), (0.58, 0.76)
DUSK_STAGGER = 0.07
DUSK_CLOSE = 0.60
DUSK_LIGHT = 0.62
DUSK_GLOW = 1.25
LANTERN_LIGHT = 0.72
BLOOM_STEPS = 60

FRAME_WIDTH = 600.0
CAMERA_CENTER = (374.0, 838.0)
DENSITY = 1.35

CHAR_SIZE = 6.75
LINE_HEIGHT = 0.90
BOLD = True
CELL_SAMPLES = (3, 5)
CELL_FILL = 0.62
BRIGHTNESS = 1.30
VIVID = 1.22
SHARPNESS = 0.80
GLOW_TINT = 0.25
EDGE_CONTRAST, EDGE_SHARE = 0.07, 0.26
EDGE_FILL = 0.35
EDGE_LIGHT = 1.12
DARKEST_LETTER = 0.030
FONT_NAMES = "consolas,jetbrainsmono,couriernew,dejavusansmono,menlo,monospace"
HUD_SIZE, HUD_MARGIN = 26, 56
USERNAME = "diamondart.dev"
HUD_COLOR = (225, 225, 230)
HUD_DIM = (136, 122, 100)

KNOT = (363.0, 968.0, 14.0)
FLOWERS = (
    ((352, 548, -42), (0.10, -0.60, 0.70), 82, 0.62),
    ((392, 648, -30), (-0.10, -0.50, 0.80), 84, 0.66),
    ((200, 606, -14), (-0.62, -0.42, 0.62), 82, 0.80),
    ((532, 616, -12), (0.50, -0.30, 0.78), 88, 0.80),
    ((468, 450, 4), (0.34, -0.66, 0.62), 102, 0.90),
    ((547, 734, 16), (0.74, -0.06, 0.62), 96, 0.92),
    ((276, 492, 24), (-0.20, -0.80, 0.56), 102, 1.00),
    ((440, 536, 32), (0.26, -0.70, 0.62), 104, 0.92),
    ((222, 812, 30), (-0.62, 0.34, 0.66), 84, 0.95),
    ((291, 622, 44), (-0.10, -0.68, 0.68), 102, 1.00),
    ((280, 732, 56), (-0.34, -0.50, 0.76), 82, 0.98),
    ((418, 732, 76), (0.03, -0.10, 0.99), 112, 1.00),
)
FEET = (352, 404, 428, 336, 322, 344, 398, 372, 440, 414, 386, 360)
FOOT_HEIGHT = (1250, 1288)
STEM_RADIUS = 4.2
EXTRA_STEMS = (((316, 850, 0), 330), ((452, 856, -6), 310), ((372, 846, 34), 378), ((440, 862, 16), 420))

PETAL_ROWS = ((21, 1.00, 4.0, 0.0), (19, 0.93, 17.0, 4.5), (9, 0.74, 34.0, 8.0))
PETAL_WIDTH = 0.108
PETAL_CURL = -26.0
PETAL_CUP, PETAL_GROOVE = 0.26, 0.065
CLOSED_RISE, CLOSED_CURL, CLOSED_LENGTH = 74.0, 34.0, 0.70
DISC_SHARE = 0.36
DISC_DOME = 0.13
FLORETS = 230
GRID = (15, 13)

LEAVES = (
    ((334, 905, 6), (268, 818, -6), 15, 16),
    ((340, 890, 2), (298, 790, -10), 14, -10),
    ((396, 900, 4), (470, 826, -8), 16, -14),
    ((386, 905, 10), (424, 872, 14), 9, 8),
    ((350, 915, 16), (322, 850, 14), 10, -8),
    ((404, 915, 0), (498, 868, -14), 13, 12),
    ((352, 1172, 12), (320, 1166, 16), 8, 6),
    ((394, 1186, 12), (424, 1216, 18), 9, -6),
)
BLOSSOMS = (((372, 838, 34), 25, 60), ((440, 850, 18), 16, 30))

LEFT_LOOP = (((357, 956), (351, 966), (354, 976)), ((353, 905), (318, 932), (312, 976)),
             ((326, 872), (280, 914), (280, 975)), ((280, 884), (252, 928), (258, 965)))
RIGHT_LOOP = (((369, 958), (375, 967), (372, 976)), ((402, 928), (418, 952), (412, 976)),
              ((454, 897), (474, 932), (456, 984)), ((508, 887), (526, 926), (506, 974)))
LEFT_TAIL = (((350, 974), (356, 980), (361, 982)), ((296, 1026), (324, 1040), (350, 1050)),
             ((260, 1096), (292, 1112), (326, 1112)), ((229, 1165), (270, 1160), (291, 1246)))
RIGHT_TAIL = (((364, 980), (374, 980), (384, 976)), ((361, 1036), (394, 1042), (424, 1026)),
              ((390, 1098), (426, 1104), (456, 1076)), ((424, 1148), (456, 1174), (476, 1212)))
BACK_TAIL = (((352, 990), (358, 992), (364, 990)), ((336, 1050), (346, 1056), (358, 1050)),
             ((312, 1100), (324, 1108), (340, 1098)), ((290, 1150), (296, 1176), (312, 1160)))
SATIN = ((LEFT_LOOP, 46, 17, 3.4), (RIGHT_LOOP, 46, 17, 3.4), (BACK_TAIL, 20, 4, 2.0),
         (RIGHT_TAIL, 34, 9, 2.6), (LEFT_TAIL, 42, 10, 2.8))
KNOT_SIZE = (16.0, 14.5, 15.0)
KNOT_DEPTH = 46.0

LIGHT_START, LIGHT_END = (-0.74, -0.46, 0.50), (0.62, -0.58, 0.54)
KEY_LIGHT, DIFFUSE_WRAP = 1.34, 0.12
KEY_COLOR, DUSK_COLOR = (255, 242, 220), (255, 186, 104)
FILL_DIRECTION, FILL_LIGHT, FILL_COLOR = (0.75, 0.15, 0.62), 0.20, (168, 184, 226)
AMBIENT, AMBIENT_COLOR = 0.11, (255, 222, 186)
THIN_LIGHT = 0.30
SHADOW_STEPS = (3, 6, 10, 15, 21, 28, 37, 48, 62, 78)
SHADOW_BIAS, SHADOW_SOFT, SHADOW_THICK = 1.2, 5.0, 70.0
SHADOW_LIGHT = 0.20
NOOK_RADIUS, NOOK_DEPTH, NOOK_DARK = 7.0, 34.0, 0.72
POOL_REACH, POOL_SWING = (300.0, 420.0), 70.0

PETAL_COLOR, PETAL_BASE = (250, 247, 240), (224, 214, 130)
DISC_HEART, DISC_MIDDLE, DISC_RIM = (120, 62, 10), (244, 132, 12), (255, 196, 24)
DISC_DARK = (54, 26, 8)
STEM_COLOR, LEAF_COLOR, CUT_COLOR = (100, 142, 48), (68, 126, 46), (236, 170, 62)
BLOSSOM_COLOR = (226, 170, 138)
SATIN_COLOR, SATIN_SHINE = (226, 166, 116), (255, 228, 184)
SATIN_LIGHT, SATIN_SHEEN = 0.72, 0.18
GLOW_COLOR = (255, 166, 36)

SWAY, TAIL_SWAY = 4.6, 9.0
SWAY_REACH = 78.0
MOTES = 120
MOTE_LIGHT, MOTE_SIZE, MOTE_RISE = 1.25, (0.9, 1.9), (60.0, 190.0)
MOTE_COLOR = (255, 196, 96)
DRIFTERS, DRIFT_FRONT = 22, 0.36
DRIFT_LENGTH, DRIFT_WIDTH = (34.0, 50.0), 0.20
DRIFT_SWING, DRIFT_LIGHT = (24.0, 62.0), 1.10
DRIFT_START = 0.9
SWEEP_TIMES = ((0.03, 0.085), (0.80, 0.855))
SWEEP_WIDTH, SWEEP_SLANT = 20.0, 0.55
SWEEP_LIGHT, SWEEP_GAIN, SWEEP_GLINT = 0.60, 0.90, 1.2
SWEEP_COLOR = (255, 236, 200)
SPARKLES = 64
SPARKLE_REACH = (12.0, 32.0)
SPARKLE_WIDTH = 1.0
SPARKLE_RATE = (3, 7)
SPARKLE_LIGHT = 3.0
SPARKLE_SHARPNESS = 7.0
SPARKLE_COLOR = (255, 240, 212)

BLOOM_SCALE = 4
BLOOM_RADII = (2, 6, 18)
BLOOM_GAINS = (0.20, 0.16, 0.12)
BLOOM_THRESHOLD = 0.40
BLOOM_CEILING = 1.0
BLOOM_TINT = (1.0, 0.84, 0.62)

NONE_M, PETAL_M, POLLEN_M, STEM_M, LEAF_M, SATIN_M, MOTE_M, SPARK_M = range(8)
WORDS = {
    PETAL_M: "dayseyedaisybloom",
    POLLEN_M: "sunlight",
    STEM_M: "stem",
    LEAF_M: "leaf",
    SATIN_M: "satinribbon",
    MOTE_M: "\u00b7*",
    SPARK_M: "*+\u00b7",
}
EDGE_CHARS = "/\\|_-=()[]<>^v~'`\",.:;+*LJTYV7rjilcoxzbdpq"
LUMA = np.array([0.30, 0.59, 0.11], np.float32)
NORMAL, ALBEDO = slice(0, 3), slice(3, 6)
GLOSS, GLOW, DEPTH, NOOK, THIN = 6, 7, 8, 9, 10
CHANNELS = 11
FAR = -90.0
TAU = 2 * math.pi


def tone(color) -> np.ndarray:
    return np.array(color, np.float32) / 255.0


def smoothstep(low, high, value):
    t = np.clip((value - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mix(first, second, amount) -> np.ndarray:
    return first + (second - first) * np.asarray(amount, np.float32)[..., None]


def progress(times, seconds: float) -> float:
    return float(np.clip((seconds - times[0]) / (times[1] - times[0]), 0.0, 1.0))


def unit(vector) -> np.ndarray:
    vector = np.asarray(vector, np.float32)
    return vector / np.maximum(np.linalg.norm(vector, axis=-1, keepdims=True), 1e-6)


def spring(value: float) -> float:
    return 1 - (1 - value) ** 3 * math.cos(1.5 * math.pi * value)


def spline(points, t: np.ndarray) -> np.ndarray:
    points = np.asarray(points, np.float32)
    padded = np.concatenate([2 * points[:1] - points[1:2], points, 2 * points[-1:] - points[-2:-1]])
    place = np.clip(t, 0.0, 1.0) * (len(points) - 1)
    index = np.minimum(place.astype(np.int64), len(points) - 2)
    f = (place - index).astype(np.float32).reshape(-1, *[1] * (points.ndim - 1))
    a, b, c, d = (padded[index + k] for k in range(4))
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def patch(rows, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return spline(np.stack([spline(row, 0.5 + 0.5 * v) for row in rows]), u)


def box_blur(image: np.ndarray, radius: int, axis: int) -> np.ndarray:
    pad = [(0, 0)] * image.ndim
    pad[axis] = (radius + 1, radius)
    total = np.cumsum(np.pad(image, pad), axis=axis, dtype=np.float32)
    size, width = image.shape[axis], 2 * radius + 1
    high = np.take(total, np.arange(width, width + size), axis=axis)
    return ((high - np.take(total, np.arange(size), axis=axis)) / width).astype(np.float32)


def soft_blur(image: np.ndarray, radius: int) -> np.ndarray:
    for _ in range(3):
        image = box_blur(box_blur(image, radius, 0), radius, 1)
    return image


def surface_normals(place: np.ndarray) -> np.ndarray:
    down, across = np.gradient(place, axis=-3), np.gradient(place, axis=-2)
    normal = np.cross(down, across)
    normal[..., -1, :, :] = normal[..., -2, :, :]
    normal = unit(normal)
    return normal * np.where(normal[..., 2:] < 0, -1, 1)


def turning(angles: np.ndarray) -> np.ndarray:
    (cx, cy, cz), (sx, sy, sz) = np.cos(angles).T, np.sin(angles).T
    zero, one = np.zeros_like(cx), np.ones_like(cx)
    tilt = np.stack([one, zero, zero, zero, cx, -sx, zero, sx, cx], -1).reshape(-1, 3, 3)
    roll = np.stack([cy, zero, sy, zero, one, zero, -sy, zero, cy], -1).reshape(-1, 3, 3)
    spin = np.stack([cz, -sz, zero, sz, cz, zero, zero, zero, one], -1).reshape(-1, 3, 3)
    return (tilt @ roll @ spin).astype(np.float32)


def stretch(count: int, fine: int) -> np.ndarray:
    place = np.linspace(0, count - 1, fine)
    low = np.minimum(place.astype(np.int64), count - 2)
    table = np.zeros((fine, count), np.float32)
    table[np.arange(fine), low] = 1 - (place - low)
    table[np.arange(fine), low + 1] = place - low
    return table


class Cloud:
    def __init__(self):
        self.places, self.traits, self.kinds = [], [], []

    def add(self, place, normal, color, kind: int, gloss=0.0, glow=0.0, nook=1.0, thin=0.0) -> None:
        shape = place.shape[:-1]
        traits = np.empty((*shape, CHANNELS), np.float32)
        traits[..., NORMAL], traits[..., ALBEDO] = normal, color
        for channel, value in ((GLOSS, gloss), (GLOW, glow), (DEPTH, place[..., 2]), (NOOK, nook), (THIN, thin)):
            traits[..., channel] = value
        self.places.append(place.reshape(-1, 3))
        self.traits.append(traits.reshape(-1, CHANNELS))
        self.kinds.append(np.full(math.prod(shape), kind, np.uint8))

    def flatten(self, scene: Scene) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        place, traits, kinds = (np.concatenate(part) for part in (self.places, self.traits, self.kinds))
        spot = np.floor(place[:, :2] * scene.k + scene.shift).astype(np.int64)
        inside = np.flatnonzero((spot >= 0).all(axis=1) & (spot[:, 0] < scene.width) & (spot[:, 1] < scene.height))
        depth = ((place[inside, 2] + 400) * 60).clip(0, 65535).astype(np.uint16)
        order = inside[np.argsort(depth, kind="stable")]
        pixel = spot[order, 1] * scene.width + spot[order, 0]
        scene.owner[pixel] = order
        pixel = pixel[scene.owner[pixel] == order]
        owner = scene.owner[pixel]
        return pixel, traits[owner], kinds[owner]


class Daisy:
    def __init__(self, size: float, light: float, rng: np.random.Generator, density: float):
        self.size, self.light = size, light
        rows = []
        for count, length, rise, lift in PETAL_ROWS:
            turn = (np.arange(count) + rng.uniform(-0.20, 0.20, count)) / count * TAU + rng.uniform(0, TAU)
            rows.append(np.stack([turn, length * rng.uniform(0.88, 1.06, count), rise + rng.normal(0, 6.5, count),
                                  np.full(count, lift), rng.uniform(0.84, 1.16, count), PETAL_CURL + rng.normal(0, 15, count),
                                  rng.uniform(-0.16, 0.16, count), rng.uniform(0, TAU, count)], -1))
        self.petals = np.concatenate(rows).astype(np.float32)
        longest, widest = size * (1 - DISC_SHARE * 0.7), 2.3 * size * PETAL_WIDTH * 1.16
        fine = (math.ceil(longest * density * 1.25) + 4, math.ceil(widest * density * 1.15) + 4)
        self.down, self.across = (stretch(count, steps) for count, steps in zip(GRID, fine))
        count = len(self.petals)
        side = rng.choice([-1, 1], count) * rng.uniform(*FLIGHT_REACH, count)
        self.flight_path = np.stack([side, -rng.uniform(*FLIGHT_RISE, count), rng.uniform(10, 60, count)], -1).astype(np.float32)
        self.flight_spin = rng.uniform(-FLIGHT_SPIN, FLIGHT_SPIN, (count, 3)).astype(np.float32)
        self.flight_start = FLIGHT_STAGGER * rng.random(count)
        self.flies = self.petals[:, 3] == 0
        self._paint(fine, rng)
        self._seed_disc(rng, density)

    def _paint(self, fine, rng: np.random.Generator) -> None:
        count = len(self.petals)
        knots = rng.uniform(-1, 1, (count, 2, 12)).astype(np.float32)
        veins = knots @ stretch(12, fine[1]).T
        u = np.linspace(0, 1, fine[0], dtype=np.float32)[None, :, None]
        grain = veins[:, :1] * (1 - u) + veins[:, 1:] * u
        shade = (1 + 0.17 * grain) * rng.uniform(0.90, 1.04, (count, 1, 1)).astype(np.float32)
        color = mix(tone(PETAL_BASE), tone(PETAL_COLOR), np.broadcast_to(smoothstep(0.02, 0.30, u), shade.shape))
        self.petal_color = color * shade[..., None]
        self.petal_nook = np.broadcast_to(0.42 + 0.58 * smoothstep(0.0, 0.42, u), shade.shape)
        self.petal_glow = LANTERN_LIGHT * (1 - u) ** 1.8 * shade

    def _seed_disc(self, rng: np.random.Generator, density: float) -> None:
        share = np.sqrt((np.arange(FLORETS) + 0.5) / FLORETS).astype(np.float32)
        turn = np.arange(FLORETS) * 2.39996 + rng.uniform(0, TAU)
        disc = DISC_SHARE * self.size
        self.floret = np.stack([share * np.cos(turn), share * np.sin(turn)], -1) * disc
        self.floret_rise = DISC_DOME * self.size * (1 - share ** 2) - 0.10 * disc * np.exp(-(share / 0.24) ** 2)
        ring = mix(tone(DISC_HEART), tone(DISC_MIDDLE), smoothstep(0.12, 0.48, share))
        self.floret_color = mix(ring, tone(DISC_RIM), smoothstep(0.50, 0.95, share)) * rng.uniform(0.62, 1.15, (FLORETS, 1))
        self.floret_share = share
        radius = 1.12 * disc / math.sqrt(FLORETS)
        side = np.linspace(-1, 1, math.ceil(2 * radius * density) + 2, dtype=np.float32)
        x, y = (axis.ravel() for axis in np.meshgrid(side, side))
        inside = x ** 2 + y ** 2 <= 1
        self.bead = np.stack([x, y, np.sqrt(np.clip(1 - x ** 2 - y ** 2, 0, 1))], -1)[inside]
        self.bead_radius = radius
        reach = np.linspace(0, 1, math.ceil(disc * density) + 2, dtype=np.float32)
        angle = np.linspace(0, TAU, math.ceil(TAU * disc * density) + 4, dtype=np.float32)
        self.dome = np.stack([reach[:, None] * np.cos(angle), reach[:, None] * np.sin(angle)], -1) * disc
        self.dome_rise = np.broadcast_to((DISC_DOME * self.size * (1 - reach ** 2))[:, None], self.dome.shape[:2])

    def build(self, place, axis, scale: float, bloom: float, since: float = math.inf) -> Cloud:
        axis = unit(axis)
        side = unit(np.cross(np.array([0.0, 1.0, 0.02], np.float32), axis))
        basis = np.stack([side, np.cross(axis, side), axis]).astype(np.float32) * scale
        place = np.asarray(place, np.float32)
        cloud = Cloud()
        self._add_petals(cloud, basis, place, bloom, since)
        self._add_disc(cloud, basis, place)
        self._add_cup(cloud, basis, place)
        return cloud

    def _add_petals(self, cloud: Cloud, basis: np.ndarray, place: np.ndarray, bloom: float, since: float) -> None:
        turn, length, rise, lift, wide, curl, skew, phase = (column[:, None] for column in self.petals.T)
        s = np.linspace(0, 1, GRID[0], dtype=np.float32)
        u, v = (1 - (1 - s) ** 1.7)[None], np.linspace(-1, 1, GRID[1], dtype=np.float32)
        opened = np.clip(bloom * (1.0 + 0.03 * lift), 0, 1)
        closed = 1 - opened
        bend = np.radians((CLOSED_RISE + 0.25 * rise) * closed + rise * opened + (CLOSED_CURL * closed + curl * opened) * u ** 1.4)
        step = np.diff(u, axis=1, prepend=0)
        reach = self.size * (1 - 0.7 * DISC_SHARE) * length * (CLOSED_LENGTH + (1 - CLOSED_LENGTH) * opened)
        out = self.size * DISC_SHARE * (0.96 - 0.035 * lift) + reach * np.cumsum(np.cos(bend) * step, axis=1)
        up = 0.4 * lift - 2 + reach * np.cumsum(np.sin(bend) * step, axis=1)
        tip = np.clip(1 - np.clip((u - 0.60) / 0.40, 0, 1) ** 2.6, 0, 1) ** 0.55
        half = self.size * PETAL_WIDTH * wide * (0.45 + 0.62 * smoothstep(0, 0.62, u)) * tip * (0.72 + 0.28 * opened)
        relief = half[..., None] * (PETAL_CUP * v ** 2 + PETAL_GROOVE * np.cos(2.6 * math.pi * v)) * (0.5 + u[..., None])
        relief = relief + 1.3 * np.sin(5 * u + phase)[..., None] * v * u[..., None]
        shift = half[..., None] * v + (skew * reach * u ** 2)[..., None]
        notch = 0.045 * reach[..., None] * (0.5 - 0.5 * np.cos(3 * math.pi * v)) * u[..., None] ** 8
        radial = out[..., None] - np.sin(bend)[..., None] * relief - np.cos(bend)[..., None] * notch
        height = up[..., None] + np.cos(bend)[..., None] * relief
        c, s = np.cos(turn)[..., None], np.sin(turn)[..., None]
        local = np.stack([radial * c - shift * s, radial * s + shift * c, height], -1)
        spot = (local @ basis + place).astype(np.float32)
        shown = slice(None)
        if since < FLIGHT_STAGGER + FLIGHT_SECONDS:
            spot, shown = self._fly(spot, since)
        coarse = np.concatenate([spot, surface_normals(spot)], -1).transpose(0, 3, 1, 2)
        fine = np.matmul(np.matmul(self.down, coarse), self.across.T).transpose(0, 2, 3, 1)
        cloud.add(fine[..., :3], fine[..., 3:], self.petal_color[shown] * self.light, PETAL_M, gloss=0.16,
                  glow=self.petal_glow[shown], nook=self.petal_nook[shown], thin=1.0)

    def _fly(self, spot: np.ndarray, since: float) -> tuple[np.ndarray, np.ndarray]:
        flown = np.where(self.flies, np.clip((since - self.flight_start) / FLIGHT_SECONDS, 0, 1), 1.0)
        shown = np.flatnonzero(flown > 0)
        left = ((1 - flown[shown]) ** 1.9).astype(np.float32)
        spot, path = spot[shown], self.flight_path[shown]
        center = spot.mean(axis=(1, 2), keepdims=True)
        size = smoothstep(0.0, 0.22, flown[shown])[:, None, None, None].astype(np.float32)
        spin = turning(self.flight_spin[shown] * left[:, None])
        drift = path * left[:, None]
        drift[:, 0] += 26 * np.sin(5.5 * left) * np.sign(path[:, 0]) * left
        turned = ((spot - center) * size).reshape(len(shown), -1, 3) @ spin
        return turned.reshape(spot.shape) + center + drift[:, None, None], shown

    def _add_disc(self, cloud: Cloud, basis: np.ndarray, place: np.ndarray) -> None:
        tilt = 2 * DISC_DOME / DISC_SHARE ** 2 / self.size
        dome = np.concatenate([self.dome, self.dome_rise[..., None]], -1)
        normal = unit(np.concatenate([self.dome * tilt, np.ones_like(self.dome_rise)[..., None]], -1) @ basis)
        cloud.add(dome @ basis + place, normal, tone(DISC_DARK) * self.light, POLLEN_M, glow=0.25)
        center = np.concatenate([self.floret, self.floret_rise[:, None]], -1)[:, None]
        bead = self.bead[None] * self.bead_radius
        lean = np.concatenate([self.floret * tilt, np.zeros((FLORETS, 1), np.float32)], -1)[:, None]
        normal = unit((self.bead[None] + 0.8 * lean) @ basis)
        shade = (0.35 + 0.65 * self.bead[:, 2])[None, :, None]
        spark = (0.35 + 0.65 * self.floret_share)[:, None] * self.bead[None, :, 2] ** 2
        cloud.add((center + bead) @ basis + place, normal, self.floret_color[:, None] * shade * self.light, POLLEN_M, gloss=0.10, glow=spark)

    def _add_cup(self, cloud: Cloud, basis: np.ndarray, place: np.ndarray) -> None:
        flat = self.dome * 1.02
        share = np.linalg.norm(flat, axis=-1) / (DISC_SHARE * self.size)
        local = np.concatenate([flat, (-3 - 0.22 * self.size * np.sqrt(np.clip(1.05 - share ** 2, 0, 1)))[..., None]], -1)
        normal = unit(np.concatenate([flat / self.size * 3, -0.6 * np.ones_like(share)[..., None]], -1) @ basis)
        cloud.add(local @ basis + place, normal, tone(LEAF_COLOR) * self.light, LEAF_M)


def add_tube(cloud: Cloud, line: np.ndarray, radius: np.ndarray, color: np.ndarray, density: float, rng: np.random.Generator) -> None:
    v = np.linspace(-1, 1, math.ceil(2 * float(radius.max()) * density) + 2, dtype=np.float32)
    along = unit(np.gradient(line, axis=0))
    side = unit(np.cross(along, np.array([0, 0, 1], np.float32)))
    front = np.cross(side, along)
    front = front * np.where(front[:, 2:] < 0, -1, 1)
    normal = side[:, None] * v[None, :, None] + front[:, None] * np.sqrt(1 - v ** 2)[None, :, None]
    grain = 1 + 0.16 * np.interp(v, np.linspace(-1, 1, 7), rng.uniform(-1, 1, 7))
    cloud.add(line[:, None] + normal * radius[:, None, None], normal, color[:, None] * grain[None, :, None], STEM_M, gloss=0.22)


class Scene:
    def __init__(self, width: int, height: int):
        self.width, self.height = width, height
        self.k = width / (FRAME_WIDTH * VIEW_WIDTH)
        self.shift = np.array([width / 2, height / 2], np.float32) - np.array(CAMERA_CENTER, np.float32) * self.k
        self.density = self.k * DENSITY
        self.owner = np.zeros(width * height, np.int64)
        self.daisies = [Daisy(size, light, np.random.default_rng((SEED, i)), self.density) for i, (_, _, size, light) in enumerate(FLOWERS)]
        rng = np.random.default_rng((SEED, 50))
        order = np.argsort(np.array([place[0] - 0.35 * place[1] for place, *_ in FLOWERS]))
        self.turn_order = np.empty(len(FLOWERS))
        self.turn_order[order] = np.linspace(0, 1, len(FLOWERS))
        self.rise_start = RISE_STAGGER * rng.permutation(len(FLOWERS)) / (len(FLOWERS) - 1)
        self.stems = [self._stem(np.array(place, np.float32) - 0.20 * size * unit(axis), unit(axis), foot, rng)
                      for (place, axis, size, _), foot in zip(FLOWERS, FEET)]
        self.extras = [self._stem(np.array(head, np.float32), np.array([0, -1, 0.1]), foot, rng) for head, foot in EXTRA_STEMS]
        self.cache: dict = {}
        self._build_sway()
        self._build_specks(np.random.default_rng((SEED, 60)))
        self._build_drifters(np.random.default_rng((SEED, 61)))

    def _stem(self, head: np.ndarray, axis: np.ndarray, foot: float, rng: np.random.Generator) -> np.ndarray:
        knot = np.array(KNOT, np.float32)
        tie = knot + np.array([np.clip((head[0] - knot[0]) * 0.10, -11, 11), 0, np.clip(0.15 * head[2], -9, 9)], np.float32)
        base = np.array([foot, rng.uniform(*FOOT_HEIGHT), rng.uniform(-4, 14)], np.float32)
        neck = head - 0.30 * np.linalg.norm(head - knot) * unit(0.5 * axis + np.array([0, -1.0, 0]))
        return spline(np.stack([base, 0.5 * (base + tie), tie, 0.5 * (tie + neck), neck, head]), np.linspace(0, 1, 64))

    def _build_sway(self) -> None:
        rng = np.random.default_rng((SEED, 70))
        anchors = [(place[0], place[1], SWAY, 0.0) for place, *_ in FLOWERS]
        anchors += [(KNOT[0], KNOT[1], 0.0, 0.0), (270, 925, 1.6, 0.0), (505, 930, 1.6, 0.0), (355, 1090, 1.0, 0.0), (370, 1270, 0.0, 0.0)]
        anchors += [(260, 1190, TAIL_SWAY, 1.0), (462, 1180, TAIL_SWAY, 1.4)]
        anchors = np.array(anchors, np.float32)
        self.sway_size, self.sway_late = anchors[:, 2], anchors[:, 3] + rng.uniform(-0.6, 0.6, len(anchors))
        self.sway_shrink = 8
        rows, cols = (math.ceil(side / self.sway_shrink) + 1 for side in (self.height, self.width))
        x = (np.arange(cols) * self.sway_shrink - self.shift[0]) / self.k
        y = (np.arange(rows) * self.sway_shrink - self.shift[1]) / self.k
        far = (x[None, :, None] - anchors[:, 0]) ** 2 + (y[:, None, None] - anchors[:, 1]) ** 2
        weight = np.exp(-far / SWAY_REACH ** 2)
        self.sway_weight = (weight / (weight.sum(axis=2, keepdims=True) + 0.02)).astype(np.float32)

    def _build_specks(self, rng: np.random.Generator) -> None:
        owner = rng.integers(0, len(FLOWERS), MOTES)
        centers = np.array([place for place, *_ in FLOWERS], np.float32)
        self.mote_place = centers[owner, :2] + rng.normal(0, 1, (MOTES, 2)) * (78, 50)
        self.mote_rise = rng.uniform(*MOTE_RISE, MOTES)
        self.mote_drift = rng.uniform(-26, 26, MOTES)
        self.mote_phase, self.mote_rate = rng.random(MOTES), rng.integers(1, 3, MOTES)
        self.mote_size = rng.uniform(*MOTE_SIZE, MOTES)
        spots = []
        for number in range(SPARKLES):
            if number % 4 == 3:
                rows = SATIN[rng.choice([0, 1, 3, 4])][0]
                spots.append(patch(rows, np.array([rng.uniform(0.3, 1)]), np.array([rng.uniform(-0.8, 0.8)]))[0, 0])
                continue
            place, _, size, _ = FLOWERS[number % len(FLOWERS)]
            angle = rng.uniform(0, TAU)
            spots.append(np.array(place[:2]) + size * rng.uniform(0.80, 1.25) * np.array([math.cos(angle), 0.85 * math.sin(angle)]))
        self.sparkle_place = np.array(spots, np.float32)
        self.sparkle_phase, self.sparkle_rate = rng.random(SPARKLES), rng.integers(*SPARKLE_RATE, SPARKLES)
        self.sparkle_reach = SPARKLE_REACH[0] + (SPARKLE_REACH[1] - SPARKLE_REACH[0]) * rng.random(SPARKLES) ** 1.6
        self.sparkle_start = rng.uniform(*SPARKLE_TIMES, SPARKLES)

    def _build_drifters(self, rng: np.random.Generator) -> None:
        self.drift_x = CAMERA_CENTER[0] + FRAME_WIDTH * ((rng.permutation(DRIFTERS) + rng.random(DRIFTERS)) / DRIFTERS - 0.5)
        self.drift_phase = (np.arange(DRIFTERS) + rng.uniform(0, 0.6, DRIFTERS)) / DRIFTERS
        self.drift_rate = rng.choice([1, 2, 2], DRIFTERS)
        self.drift_swing = rng.uniform(*DRIFT_SWING, DRIFTERS)
        self.drift_spin = rng.uniform(0, TAU, (DRIFTERS, 3))
        self.drift_turns = rng.choice([-2, -1, 1, 2], (DRIFTERS, 3))
        self.drift_front = rng.permutation(DRIFTERS) < DRIFT_FRONT * DRIFTERS
        length = rng.uniform(*DRIFT_LENGTH, DRIFTERS) * np.where(self.drift_front, 1.15, 0.85)
        u = np.linspace(0, 1, math.ceil(1.15 * DRIFT_LENGTH[1] * 1.3 * self.density) + 3, dtype=np.float32)[:, None]
        v = np.linspace(-1, 1, math.ceil(2.6 * DRIFT_LENGTH[1] * DRIFT_WIDTH * 1.3 * self.density) + 4, dtype=np.float32)[None]
        half = DRIFT_WIDTH * (0.45 + 0.62 * smoothstep(0, 0.62, u)) * np.clip(1 - np.clip((u - 0.6) / 0.4, 0, 1) ** 2.6, 0, 1) ** 0.55
        shape = np.stack([half * v, (u - 0.5) * np.ones_like(v), 0.55 * (u - 0.5) ** 2 + 0.5 * half * v ** 2], -1)
        self.drift_shape = (shape[None] * length[:, None, None, None]).astype(np.float32)
        self.drift_color = mix(tone(PETAL_BASE), tone(PETAL_COLOR), smoothstep(0.02, 0.30, u) * np.ones_like(v))
        self.drift_color = self.drift_color * (1 - 0.16 * np.cos(2.6 * math.pi * v) ** 2)[..., None]

    def _drift(self, seconds: float, turn: float, dusk: float, dawn: float) -> None:
        age = (self.drift_rate * turn + self.drift_phase) % 1.0
        entered = seconds - age * LOOP_SECONDS / self.drift_rate
        wave = TAU * (2 * age + self.drift_phase)
        tall = self.height / self.k + 4 * DRIFT_LENGTH[1]
        x = self.drift_x + self.drift_swing * np.sin(wave)
        y = CAMERA_CENTER[1] + tall * (age - 0.5) + 0.35 * self.drift_swing * np.cos(2 * wave)
        spin = turning(self.drift_spin + TAU * self.drift_turns * age[:, None])
        key = (tone(KEY_COLOR) + (tone(DUSK_COLOR) - tone(KEY_COLOR)) * dusk) * KEY_LIGHT * dawn * (1 - (1 - DUSK_LIGHT) * dusk)
        for i in np.flatnonzero(entered >= DRIFT_START):
            place = self.drift_shape[i] @ spin[i]
            facing = surface_normals(place) @ self.light
            light = 0.20 + np.clip(facing, 0, 1) + THIN_LIGHT * np.clip(0.35 - facing, 0, 1)
            spot = np.floor((place[..., :2] + (x[i], y[i])) * self.k + self.shift).astype(np.int64)
            inside = ((spot >= 0) & (spot < (self.width, self.height))).all(axis=2)
            target = spot[..., 1][inside] * self.width + spot[..., 0][inside]
            color = (self.drift_color * light[..., None])[inside] * key * DRIFT_LIGHT * (1.0 if self.drift_front[i] else 0.55)
            if not self.drift_front[i]:
                free = self.kind[target] == NONE_M
                target, color = target[free], color[free]
            self.image[target], self.kind[target] = color, PETAL_M

    def _band(self, x, y, turn: float):
        light = 0.0
        for begin, end in SWEEP_TIMES:
            age = (turn - begin) / (end - begin)
            if 0 <= age <= 1:
                line = x - CAMERA_CENTER[0] + SWEEP_SLANT * (y - CAMERA_CENTER[1]) - 640 * (2 * age - 1)
                light = light + np.exp(-(line / SWEEP_WIDTH) ** 2) + 0.35 * np.exp(-((line + 2.4 * SWEEP_WIDTH) / (0.4 * SWEEP_WIDTH)) ** 2)
        return light

    def _sweep(self, turn: float) -> None:
        lit = np.flatnonzero(self.kind)
        band = self._band((lit % self.width - self.shift[0]) / self.k, (lit // self.width - self.shift[1]) / self.k, turn)
        if np.ndim(band) == 0:
            return
        near = band > 0.01
        lit, band = lit[near], band[near, None].astype(np.float32)
        part = self.image[lit]
        self.image[lit] = part * (1 + SWEEP_GAIN * band) + SWEEP_LIGHT * band * part.max(axis=1, keepdims=True) ** 0.5 * tone(SWEEP_COLOR)

    def _dusk(self, turn: float, order: float = 0.5) -> float:
        late = DUSK_STAGGER * (order - 0.5)
        asleep = smoothstep(DUSK_TIMES[0] + late, DUSK_TIMES[1] + late, turn)
        return float(asleep * (1 - smoothstep(DAWN_TIMES[0] + late, DAWN_TIMES[1] + late, turn)))

    def _flower(self, index: int, seconds: float, turn: float):
        place, axis, size, _ = FLOWERS[index]
        if seconds >= INTRO_SECONDS:
            level = round((1 - DUSK_CLOSE * self._dusk(turn, self.turn_order[index])) * BLOOM_STEPS)
            self.blooms.append(level / BLOOM_STEPS)
            if self.cache.get(index, (None,))[0] != level:
                self.cache[index] = (level, self.daisies[index].build(place, axis, 1.0, level / BLOOM_STEPS).flatten(self))
            return self.cache[index][1]
        grown = 1 - (1 - progress((self.rise_start[index], self.rise_start[index] + RISE_SECONDS), seconds)) ** 2.2
        start = BLOOM_TIMES[0] + (BLOOM_TIMES[1] - BLOOM_TIMES[0]) * self.turn_order[index]
        bloom = float(1 - (1 - smoothstep(start, start + BLOOM_SECONDS, seconds)) ** 1.6)
        self.blooms.append(bloom)
        if grown <= 0:
            return None
        before, head = spline(self.stems[index], np.array([max(0.0, grown - 0.06), grown]))
        settle = float(smoothstep(0.55, 1.0, grown))
        facing = unit(unit(head - before + (0, 0, 1e-3)) * (1 - settle) + unit(axis) * settle)
        scale = 0.34 + 0.40 * grown + 0.26 * bloom
        center = head + 0.20 * size * scale * facing
        landed = progress((start + BLOOM_SECONDS - 0.1, start + BLOOM_SECONDS + 0.3), seconds)
        self.heads.append((center, max((1 - bloom) * min(1.0, 5 * grown), LANDING_LIGHT * math.sin(math.pi * landed))))
        return self.daisies[index].build(center, facing, scale, bloom, seconds - start).flatten(self)

    def _greens(self, seconds: float) -> Cloud:
        cloud = Cloud()
        rng = np.random.default_rng((SEED, 80))
        starts = [*self.rise_start, *np.linspace(0.1, 0.5, len(self.extras))]
        for line, start in zip([*self.stems, *self.extras], starts):
            grown = 1 - (1 - progress((start, start + RISE_SECONDS), seconds)) ** 2.2
            grain = np.random.default_rng(rng.integers(1 << 30))
            if grown <= 0.01:
                continue
            t = np.linspace(0, grown, math.ceil(760 * grown * self.density))
            radius = STEM_RADIUS * (1.08 - 0.22 * t).astype(np.float32)
            color = mix(tone(CUT_COLOR), tone(STEM_COLOR), smoothstep(0.0, 0.05, t)) * (0.72 + 0.28 * grain.random())
            add_tube(cloud, spline(line, t), radius, color, self.density, grain)
        grown = float(smoothstep(*LEAF_TIMES, seconds))
        if grown > 0:
            for base, tip, width, bend in LEAVES:
                self._leaf(cloud, np.array(base, np.float32), np.array(tip, np.float32), width, bend, grown)
            for center, radius, count in BLOSSOMS:
                self._blossom(cloud, np.array(center, np.float32), radius * grown, count, rng)
        return cloud

    def _leaf(self, cloud: Cloud, base: np.ndarray, tip: np.ndarray, width: float, bend: float, grown: float) -> None:
        span = (tip - base) * grown
        length = float(np.linalg.norm(span))
        u = np.linspace(0, 1, math.ceil(1.2 * length * self.density) + 3, dtype=np.float32)
        v = np.linspace(-1, 1, math.ceil(2 * width * self.density) + 4, dtype=np.float32)
        side = unit(np.array([-span[1], span[0], 0.0]))
        line = base + span * u[:, None] + side * (bend * grown * np.sin(math.pi * u))[:, None]
        half = width * grown * np.sin(3.14 * (0.08 + 0.92 * u)) ** 0.8
        place = line[:, None] + side * (half[:, None] * v)[..., None]
        place[..., 2] += 0.35 * half[:, None] * np.abs(v) + 6 * np.sin(math.pi * u)[:, None]
        vein = 1 + 0.25 * np.exp(-(v / 0.10) ** 2) + 0.10 * np.sin(26 * u[:, None] - 5 * np.abs(v))
        cloud.add(place, surface_normals(place), tone(LEAF_COLOR) * vein[..., None], LEAF_M, gloss=0.18, thin=0.5)

    def _blossom(self, cloud: Cloud, center: np.ndarray, radius: float, count: int, rng: np.random.Generator) -> None:
        direction = unit(rng.normal(0, 1, (count, 3)) + (0, -0.3, 0.8))
        size = 0.27 * radius
        side = np.linspace(-1, 1, math.ceil(2.4 * size * self.density) + 3, dtype=np.float32)
        x, y = np.meshgrid(side, side)
        reach, angle = np.sqrt(x ** 2 + y ** 2), np.arctan2(y, x)
        for way in direction:
            frill = 0.72 + 0.28 * np.cos(5 * angle + rng.uniform(0, TAU))
            inside = reach < frill
            dome = np.stack([x, y, 0.8 * np.sqrt(np.clip(1 - reach ** 2, 0, 1)) + 0.3 * np.sin(7 * x + rng.uniform(0, TAU))], -1)
            place = center + way * (radius - size) * (1, 0.8, 0.7) + dome * size
            cloud.add(place[inside], surface_normals(place)[inside], tone(BLOSSOM_COLOR) * rng.uniform(0.6, 1.1), LEAF_M,
                      nook=(0.4 + 0.6 * reach / frill)[inside])

    def _bow(self, seconds: float) -> Cloud | None:
        tied = float(smoothstep(*KNOT_TIMES, seconds))
        if tied <= 0:
            return None
        cloud = Cloud()
        loop, tail = spring(progress(LOOP_TIMES, seconds)), float(smoothstep(*TAIL_TIMES, seconds))
        for number, (rows, depth, bulge, folds) in enumerate(SATIN):
            grown = loop if number < 2 else tail
            if grown > 0.01:
                self._satin(cloud, rows, depth, bulge, folds, grown, number < 2, np.random.default_rng((SEED, 90 + number)))
        turn = np.linspace(0, math.pi, math.ceil(60 * self.density), dtype=np.float32)
        tall = np.linspace(-1, 1, math.ceil(50 * self.density), dtype=np.float32)[:, None]
        ring = np.sqrt(np.clip(1 - np.abs(tall) ** 2.6, 0, 1))
        wrap = 1 + 0.06 * np.sin(9 * tall + 1.6 * np.cos(turn) + 1)
        wide, high, deep = np.array(KNOT_SIZE) * tied
        place = np.stack([wide * ring * np.cos(turn) * wrap, high * tall * np.ones_like(wrap), deep * ring * np.sin(turn) * wrap], -1)
        place = (place + (KNOT[0], KNOT[1], KNOT_DEPTH)).astype(np.float32)
        cloud.add(place, surface_normals(place), tone(SATIN_COLOR), SATIN_M, gloss=1.0)
        return cloud

    def _satin(self, cloud: Cloud, rows, depth: float, bulge: float, folds: float, grown: float, is_loop: bool, rng: np.random.Generator) -> None:
        reach = 1.0 if is_loop else grown
        u = np.linspace(0, reach, math.ceil((170 if is_loop else 300) * reach * self.density) + 4, dtype=np.float32)
        v = np.linspace(-1, 1, math.ceil((130 if is_loop else 100) * self.density), dtype=np.float32)
        flat = patch(rows, u, v)
        if is_loop:
            knot = np.array(KNOT[:2], np.float32)
            flat = knot + (flat - knot) * np.array([grown, 0.35 + 0.65 * grown], np.float32)
        u, w = u[:, None], v[None]
        phase = rng.uniform(0, TAU, 4)
        gather = np.exp(-u / 0.30)
        body = np.sin(3.14 * (0.04 + 0.96 * u)) ** 0.8
        height = body * (1 - 0.75 * w ** 2) if is_loop else 0.7 * np.sin(4.4 * u + phase[0] + 0.7 * w) * smoothstep(0, 0.3, u)
        height = bulge * height + folds * (1.0 + 0.6 * u) * np.sin(folds * 1.5 * w + phase[1] + 2.2 * u) * smoothstep(0.02, 0.25, u)
        height = height + 2.4 * gather * np.sin(11 * w + phase[2]) + 1.5 * np.sin(6.5 * w - 5.0 * u + phase[3]) * body
        place = np.concatenate([flat, (depth + height).astype(np.float32)[..., None]], -1)
        hem = 1 - 0.22 * np.exp(-((np.abs(w) - 0.93) / 0.018) ** 2)
        cloud.add(place, surface_normals(place), tone(SATIN_COLOR) * (hem * (1 - 0.45 * gather))[..., None], SATIN_M, gloss=1.0, thin=0.25)

    def _gather(self, seconds: float, turn: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        self.blooms, self.heads = [], []
        parts = [self._flower(index, seconds, turn) for index in range(len(FLOWERS))]
        key = tuple(self.blooms) if seconds >= INTRO_SECONDS else None
        if key and self.cache.get("scene", (None,))[0] == key:
            return self.cache["scene"][1]
        if key and "still" not in self.cache:
            self.cache["still"] = [self._greens(seconds).flatten(self), self._bow(seconds).flatten(self)]
        if key:
            parts += self.cache["still"]
        else:
            parts += [cloud.flatten(self) for cloud in (self._greens(seconds), self._bow(seconds)) if cloud and cloud.places]
        traits = np.zeros((self.width * self.height, CHANNELS), np.float32)
        traits[:, DEPTH] = FAR
        kind = np.zeros(self.width * self.height, np.uint8)
        for pixel, values, kinds in filter(None, parts):
            near = np.flatnonzero(values[:, DEPTH] > traits[pixel, DEPTH])
            traits[pixel[near]] = values[near]
            kind[pixel[near]] = kinds[near]
        depth = traits[:, DEPTH].reshape(self.height, self.width)
        around = soft_blur(np.maximum(depth, -45), max(1, round(NOOK_RADIUS * self.k / 1.7))).ravel()
        shown = np.flatnonzero(kind)
        traits = traits[shown]
        traits[:, NOOK] *= 1 - NOOK_DARK * smoothstep(0, NOOK_DEPTH, around[shown] - traits[:, DEPTH])
        result = shown, traits, kind
        if key:
            self.cache["scene"] = (key, result)
        return result

    def _shadow(self, shown: np.ndarray, depth: np.ndarray) -> np.ndarray:
        field = np.full(self.width * self.height, FAR, np.float32)
        field[shown] = depth
        x, y = (shown % self.width).astype(np.float32), (shown // self.width).astype(np.float32)
        dark = np.zeros(len(shown), np.float32)
        for step in SHADOW_STEPS:
            column = np.clip(x + self.light[0] * step * self.k, 0, self.width - 1).astype(np.int64)
            row = np.clip(y + self.light[1] * step * self.k, 0, self.height - 1).astype(np.int64)
            above = field[row * self.width + column] - depth - self.light[2] * step
            dark = np.maximum(dark, np.clip((above - SHADOW_BIAS) / (SHADOW_SOFT + 0.12 * step), 0, 1) * (above < SHADOW_THICK))
        return 1 - (1 - SHADOW_LIGHT) * dark

    def render(self, seconds: float) -> tuple[np.ndarray, np.ndarray, float, float]:
        turn = ((seconds - INTRO_SECONDS) / LOOP_SECONDS) % 1.0
        dusk = self._dusk(turn) if seconds >= INTRO_SECONDS else 0.0
        shown, traits, kind = self._gather(seconds, turn)
        swing = 0.5 - 0.5 * math.cos(TAU * turn)
        self.light = unit(np.array(LIGHT_START) * (1 - swing) + np.array(LIGHT_END) * swing + (0, 0, 0.30 * math.sin(math.pi * swing)))
        dawn = 0.30 + 0.70 * float(smoothstep(0.2, 2.6, seconds))
        image = np.zeros((self.width * self.height, 3), np.float32)
        if len(shown):
            image[shown] = self._shade(shown, traits, kind[shown], dusk, dawn, swing)
        image, kind = self._swing(image.reshape(self.height, self.width, 3), kind.reshape(self.height, self.width), turn)
        self.image, self.kind = image.reshape(-1, 3), kind.reshape(-1)
        self._drift(seconds, turn, dusk, dawn)
        if seconds >= INTRO_SECONDS:
            self._sweep(turn)
        self._motes(seconds, turn, dusk)
        self._sparkle(seconds, turn, dusk)
        return image, kind, float(np.mean(self.blooms)), dawn * (1 - (1 - DUSK_LIGHT) * dusk)

    def _shade(self, shown, traits, kind, dusk: float, dawn: float, swing: float) -> np.ndarray:
        normal, albedo, nook = traits[:, NORMAL], traits[:, ALBEDO], traits[:, NOOK]
        facing = normal @ self.light
        lit = np.clip((facing + DIFFUSE_WRAP) / (1 + DIFFUSE_WRAP), 0, 1) + THIN_LIGHT * traits[:, THIN] * np.clip(0.35 - facing, 0, 1)
        x = ((shown % self.width) - self.shift[0]) / self.k - CAMERA_CENTER[0] - POOL_SWING * (2 * swing - 1)
        y = ((shown // self.width) - self.shift[1]) / self.k - CAMERA_CENTER[1] + 60
        pool = 0.34 + 0.66 * np.exp(-0.5 * ((x / POOL_REACH[0]) ** 2 + (y / POOL_REACH[1]) ** 2) ** 1.4)
        power = KEY_LIGHT * dawn * (1 - (1 - DUSK_LIGHT) * dusk) * pool * self._shadow(shown, traits[:, DEPTH])
        key = tone(KEY_COLOR) + (tone(DUSK_COLOR) - tone(KEY_COLOR)) * max(dusk, 0.8 * (1 - dawn))
        shine = np.clip(normal @ unit(self.light + np.array([0, 0, 1], np.float32)), 0, 1)
        satin = kind == SATIN_M
        gleam = np.where(satin, SATIN_LIGHT * shine ** 26 + SATIN_SHEEN * shine ** 5, traits[:, GLOSS] * shine ** 14)
        light = (lit * power * (0.35 + 0.65 * nook))[:, None] * key
        light += (AMBIENT * dawn * nook)[:, None] * tone(AMBIENT_COLOR)
        light += (FILL_LIGHT * dawn * nook * np.clip(normal @ unit(FILL_DIRECTION), 0, 1))[:, None] * tone(FILL_COLOR)
        color = albedo * light + (gleam * power * nook)[:, None] * key * np.where(satin[:, None], tone(SATIN_SHINE), 1.0)
        ember = DUSK_GLOW * max(dusk, 0.6 * (1 - dawn))
        return color + (ember * traits[:, GLOW])[:, None] * tone(GLOW_COLOR)

    def _wind(self, turn: float) -> np.ndarray:
        phase = TAU * turn - self.sway_late
        across = self.sway_size * (np.sin(phase) + 0.35 * np.sin(2 * phase + 0.8))
        return np.stack([across, 0.32 * self.sway_size * np.sin(2 * phase + 1.9)], -1).astype(np.float32)

    def _swing(self, image: np.ndarray, kind: np.ndarray, turn: float) -> tuple[np.ndarray, np.ndarray]:
        self.bend = (self.sway_weight @ self._wind(turn)) * self.k
        rows, cols = np.flatnonzero(kind.any(axis=1)), np.flatnonzero(kind.any(axis=0))
        if not len(rows):
            return image, kind
        slack = math.ceil(1.5 * TAIL_SWAY * self.k) + 1
        top, bottom = max(0, rows[0] - slack), min(self.height, rows[-1] + slack + 1)
        left, right = max(0, cols[0] - slack), min(self.width, cols[-1] + slack + 1)
        y, x = np.arange(top, bottom, dtype=np.float32), np.arange(left, right, dtype=np.float32)
        row, col = (y / self.sway_shrink).astype(np.int64), (x / self.sway_shrink).astype(np.int64)
        fy, fx = (y / self.sway_shrink - row)[:, None, None], (x / self.sway_shrink - col)[None, :, None]
        tall = self.bend[row] * (1 - fy) + self.bend[row + 1] * fy
        move = tall[:, col] * (1 - fx) + tall[:, col + 1] * fx
        sx = np.clip(x[None] - move[..., 0], 0, self.width - 1.01).ravel()
        sy = np.clip(y[:, None] - move[..., 1], 0, self.height - 1.01).ravel()
        ix, iy = sx.astype(np.int64), sy.astype(np.int64)
        fx, fy = (sx - ix)[:, None].astype(np.float32), (sy - iy)[:, None].astype(np.float32)
        base, flat = iy * self.width + ix, image.reshape(-1, 3)
        upper = flat.take(base, axis=0) * (1 - fx) + flat.take(base + 1, axis=0) * fx
        lower = flat.take(base + self.width, axis=0) * (1 - fx) + flat.take(base + self.width + 1, axis=0) * fx
        result, kinds = np.zeros_like(image), np.zeros_like(kind)
        size = (bottom - top, right - left)
        result[top:bottom, left:right] = (upper * (1 - fy) + lower * fy).reshape(*size, 3)
        near = base + (fx[:, 0] > 0.5) + self.width * (fy[:, 0] > 0.5)
        kinds[top:bottom, left:right] = kind.ravel().take(near).reshape(size)
        return result, kinds

    def _spot(self, x: float, y: float, reach: int):
        left, right = max(0, int(x) - reach), min(self.width, int(x) + reach + 1)
        top, bottom = max(0, int(y) - reach), min(self.height, int(y) + reach + 1)
        if left >= right or top >= bottom:
            return None
        dx, dy = np.abs(np.arange(left, right) + 0.5 - x)[None], np.abs(np.arange(top, bottom) + 0.5 - y)[:, None]
        return dx, dy, (np.arange(top, bottom)[:, None] * self.width + np.arange(left, right)).ravel()

    def _dot(self, place, size: float, light: float, color: np.ndarray) -> None:
        x, y = np.asarray(place[:2]) * self.k + self.shift
        size = max(0.75, size * self.k)
        spot = self._spot(x, y, math.ceil(2.5 * size))
        if spot:
            dx, dy, target = spot
            glow = (light * np.exp(-(dx ** 2 + dy ** 2) / size ** 2)).ravel().astype(np.float32)
            self.image[target] += glow[:, None] * color
            self.kind[target[glow > 0.25]] = MOTE_M

    def _motes(self, seconds: float, turn: float, dusk: float) -> None:
        age = (self.mote_rate * turn + self.mote_phase) % 1.0
        light = MOTE_LIGHT * np.sin(math.pi * age) ** 1.5 * (0.30 + 0.70 * dusk) * float(smoothstep(1.2, 3.0, seconds))
        x = self.mote_place[:, 0] + self.mote_drift * np.sin(TAU * (age + self.mote_phase))
        y = self.mote_place[:, 1] - self.mote_rise * (age - 0.3)
        for i in np.flatnonzero(light > 0.06):
            self._dot((x[i], y[i]), self.mote_size[i], float(light[i]), tone(MOTE_COLOR))
        for place, power in self.heads:
            if power > 0.03:
                self._dot(place, 7.0, 0.5 * SEED_LIGHT * power, tone(GLOW_COLOR))
                self._star(*(place[:2] * self.k + self.shift), 20.0, power, tone(MOTE_COLOR))

    def _sparkle(self, seconds: float, turn: float, dusk: float) -> None:
        pulse = (0.5 + 0.5 * np.cos(TAU * (self.sparkle_rate * turn + self.sparkle_phase))) ** SPARKLE_SHARPNESS
        pulse = pulse * smoothstep(self.sparkle_start, self.sparkle_start + 0.3, seconds) * (1 - 0.6 * dusk)
        if seconds >= INTRO_SECONDS:
            pulse = np.minimum(pulse + SWEEP_GLINT * self._band(*self.sparkle_place.T, turn), 1.2)
        for i in np.flatnonzero(pulse > 0.03):
            x, y = self.sparkle_place[i] * self.k + self.shift
            row = int(np.clip(y / self.sway_shrink, 0, self.bend.shape[0] - 1))
            col = int(np.clip(x / self.sway_shrink, 0, self.bend.shape[1] - 1))
            self._star(x + self.bend[row, col, 0], y + self.bend[row, col, 1], self.sparkle_reach[i], float(pulse[i]), tone(SPARKLE_COLOR))

    def _star(self, x: float, y: float, reach: float, light: float, color: np.ndarray) -> None:
        arm = reach * self.k * (0.45 + 0.55 * light)
        spot = self._spot(x, y, math.ceil(1.5 * arm))
        if not spot:
            return
        dx, dy, target = spot
        thin = max(0.6, SPARKLE_WIDTH * self.k)
        star = np.exp(-(dy / thin) ** 2 - (dx / (0.55 * arm)) ** 2) + np.exp(-(dx / thin) ** 2 - (dy / (0.55 * arm)) ** 2)
        star += 0.8 * np.exp(-(dx ** 2 + dy ** 2) / (2.2 * self.k) ** 2)
        star = (SPARKLE_LIGHT * light * star).ravel().astype(np.float32)
        self.image[target] += star[:, None] * color
        self.kind[target[star > 0.35]] = SPARK_M


def load_font(size: int, bold: bool = False) -> pygame.font.Font:
    return pygame.font.Font(pygame.font.match_font(FONT_NAMES, bold=bold), size)


class Painter:
    def __init__(self, width: int, height: int):
        self.size = (width, height)
        self.k = width / WIDTH
        self.canvas = pygame.Surface(self.size, 0, 32)
        size = max(5, round(CHAR_SIZE * self.k))
        font = load_font(size, BOLD)
        self.cell_w = font.size("0")[0]
        self.cell_h = max(1, round(size * LINE_HEIGHT))
        self.cols, self.rows = width // self.cell_w, height // self.cell_h
        self.grid_size = (self.cols * self.cell_w, self.rows * self.cell_h)
        self.hud_font = load_font(max(11, round(HUD_SIZE * self.k)))
        self.sample = (self.cols * CELL_SAMPLES[0], self.rows * CELL_SAMPLES[1])
        self.scene = Scene(self.sample[0], round(self.sample[0] * self.grid_size[1] / self.grid_size[0]))
        self._build_atlas(font)
        self._build_letters()
        self._build_bloom()

    def _build_atlas(self, font: pygame.font.Font) -> None:
        self.chars = sorted(set(" " + "".join(WORDS.values()) + EDGE_CHARS))
        self.blank = self.chars.index(" ")
        self.atlas = np.zeros((len(self.chars), self.cell_w, self.cell_h), np.uint32)
        shapes = np.zeros((len(self.chars), CELL_SAMPLES[0] * CELL_SAMPLES[1]), np.float32)
        for i, char in enumerate(self.chars):
            cell = pygame.Surface((self.cell_w, self.cell_h), 0, 32)
            glyph = font.render(char, True, (255, 255, 255))
            cell.blit(glyph, (0, (self.cell_h - glyph.get_height()) // 2))
            self.atlas[i] = pygame.surfarray.array3d(cell)[:, :, 0].astype(np.uint32) * 0x010101
            small = pygame.transform.smoothscale(cell, CELL_SAMPLES)
            shapes[i] = pygame.surfarray.array3d(small)[:, :, 0].T.ravel() / 255.0
        self.edge_codes = np.array([self.chars.index(char) for char in dict.fromkeys(EDGE_CHARS)])
        shapes = shapes[self.edge_codes]
        shapes = shapes - shapes.mean(axis=1, keepdims=True)
        self.edge_shapes = (shapes / np.maximum(np.linalg.norm(shapes, axis=1, keepdims=True), 1e-6)).T

    def _build_letters(self) -> None:
        row, col = np.mgrid[0:self.rows, 0:self.cols]
        self.letters = np.full((SPARK_M + 1, self.rows, self.cols), self.blank, np.int64)
        for kind, word in WORDS.items():
            codes = np.array([self.chars.index(char) for char in word])
            self.letters[kind] = codes[(col + 5 * row) % len(word)]

    def _build_bloom(self) -> None:
        self.shrink = max(1, round(BLOOM_SCALE * self.scene.width / WIDTH))
        self.small = tuple(math.ceil(side / self.shrink) for side in (self.scene.height, self.scene.width))
        self.lerp = []
        for full, small in zip((self.scene.height, self.scene.width), self.small):
            place = np.clip((np.arange(full) + 0.5) / self.shrink - 0.5, 0, small - 1)
            low = np.minimum(place.astype(np.int64), small - 2)
            self.lerp.append((low, (place - low).astype(np.float32)))

    def _bloom(self, image: np.ndarray) -> np.ndarray:
        rows, cols = self.small
        padded = np.zeros((rows * self.shrink, cols * self.shrink, 3), np.float32)
        padded[:image.shape[0], :image.shape[1]] = np.minimum(image, BLOOM_CEILING)
        small = padded.reshape(rows, self.shrink, cols, self.shrink, 3).mean(axis=(1, 3))
        peak = small.max(axis=2, keepdims=True)
        bright = small * np.clip((peak - BLOOM_THRESHOLD) / (1 - BLOOM_THRESHOLD), 0, 1)
        glow = sum(gain * soft_blur(bright, max(1, round(radius * self.scene.width / WIDTH * BLOOM_SCALE / self.shrink))) for radius, gain in zip(BLOOM_RADII, BLOOM_GAINS))
        glow = np.maximum(glow * np.array(BLOOM_TINT, np.float32) - 0.003, 0)
        (low, part), (left, share) = self.lerp
        glow = glow[low] * (1 - part)[:, None, None] + glow[low + 1] * part[:, None, None]
        return glow[:, left] * (1 - share)[None, :, None] + glow[:, left + 1] * share[None, :, None]

    def _cells(self, image: np.ndarray, kind: np.ndarray):
        across, down = CELL_SAMPLES
        if image.shape[:2] != self.sample[::-1]:
            surface = pygame.surfarray.make_surface((np.clip(image, 0, 1) * 255).astype(np.uint8).transpose(1, 0, 2))
            surface = pygame.transform.smoothscale(surface, self.sample)
            image = pygame.surfarray.array3d(surface).transpose(1, 0, 2).astype(np.float32) / 255.0
        blocks = image.reshape(self.rows, down, self.cols, across, 3).transpose(0, 2, 1, 3, 4)
        row = ((np.arange(self.sample[1]) + 0.5) * kind.shape[0] / self.sample[1]).astype(np.int64)
        col = ((np.arange(self.sample[0]) + 0.5) * kind.shape[1] / self.sample[0]).astype(np.int64)
        kind = kind[row[:, None], col].reshape(self.rows, down, self.cols, across).max(axis=(1, 3))
        return blocks.reshape(self.rows, self.cols, down * across, 3), kind

    def _characters(self, blocks: np.ndarray, kind: np.ndarray):
        color = blocks.mean(axis=2)
        char = np.take_along_axis(self.letters, kind[None].astype(np.int64), axis=0)[0]
        char[color.max(axis=2) < DARKEST_LETTER] = self.blank
        level = np.maximum(color @ LUMA, 1e-4)
        around = box_blur(box_blur(level, 1, 0), 1, 1)
        color = color * np.clip(1 + SHARPNESS * (1 - around / level), 0.65, 1.5)[..., None]
        front = self._expose(color)
        back = front * CELL_FILL
        light = blocks @ LUMA
        low, high = light.min(axis=2), light.max(axis=2)
        edge = np.flatnonzero(((high - low) > np.maximum(EDGE_CONTRAST, EDGE_SHARE * high)).ravel())
        block, light = blocks.reshape(-1, *blocks.shape[2:])[edge], light.reshape(-1, light.shape[2])[edge]
        low, high = low.ravel()[edge, None], high.ravel()[edge, None]
        share = (light - low) / (high - low)
        match = (share - share.mean(axis=1, keepdims=True)) @ self.edge_shapes
        star = kind.ravel()[edge] == SPARK_M
        char.reshape(-1)[edge] = np.where(star, char.ravel()[edge], self.edge_codes[np.argmax(match, axis=1)])
        bright = (block * (share ** 2)[..., None]).sum(axis=1) / (share ** 2).sum(axis=1, keepdims=True)
        dark = (block * ((1 - share) ** 2)[..., None]).sum(axis=1) / ((1 - share) ** 2).sum(axis=1, keepdims=True)
        front.reshape(-1, 3)[edge] = self._expose(bright * EDGE_LIGHT)
        back.reshape(-1, 3)[edge] = self._expose(dark + (block.mean(axis=1) - dark) * EDGE_FILL) * CELL_FILL
        return char, front, back

    @staticmethod
    def _expose(color: np.ndarray) -> np.ndarray:
        gray = (color @ LUMA)[..., None]
        color = np.maximum(gray + (color - gray) * VIVID, 0) * BRIGHTNESS
        peak = np.maximum(color.max(axis=-1, keepdims=True), 1e-6)
        shown = np.where(peak > 0.75, 1 - 0.25 * np.exp(-(np.maximum(peak, 0.75) - 0.75) / 0.25), peak)
        color = color * (shown / peak)
        return color + (shown - color) * 0.60 * smoothstep(0.85, 2.2, peak)

    def _layer(self, color: np.ndarray) -> pygame.Surface:
        pixels = (np.clip(color, 0, 1) * 255 + 0.5).astype(np.uint8).transpose(1, 0, 2)
        return pygame.transform.scale(pygame.surfarray.make_surface(pixels), self.grid_size).convert(self.canvas)

    def draw(self, seconds: float) -> pygame.Surface:
        image, kind, bloom_share, daylight = self.scene.render(seconds)
        glow = self._bloom(image)
        char, front, back = self._characters(*self._cells(image + GLOW_TINT * glow, kind))
        ink = self.atlas[char.T].transpose(0, 2, 1, 3).reshape(self.grid_size)
        mask = pygame.Surface(self.grid_size, 0, 32)
        pygame.surfarray.blit_array(mask, ink)
        letters = self._layer(front)
        letters.blit(mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        pygame.surfarray.blit_array(mask, 0xFFFFFF - ink)
        ground = self._layer(back)
        ground.blit(mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        letters.blit(ground, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        light = pygame.surfarray.make_surface((np.clip(glow, 0, 1) * 255 + 0.5).astype(np.uint8).transpose(1, 0, 2))
        self.canvas.fill(BACKGROUND)
        self.canvas.blit(pygame.transform.smoothscale(light, self.grid_size), (0, 0))
        self.canvas.blit(letters, (0, 0), special_flags=pygame.BLEND_RGB_MAX)
        self._draw_hud(bloom_share, daylight, int((char != self.blank).sum()))
        return self.canvas

    def _draw_hud(self, bloom: float, daylight: float, letters: int) -> None:
        font, margin = self.hud_font, round(HUD_MARGIN * self.k)
        line = round(font.get_linesize() * 1.25)
        lines = ((USERNAME, HUD_COLOR),
                 (f"bloom {bloom:4.0%}   daylight {daylight:4.0%}", HUD_DIM),
                 (f"letters {letters:,}", HUD_DIM))
        top = self.size[1] - margin - line * len(lines)
        for i, (text, color) in enumerate(lines):
            self.canvas.blit(font.render(text, True, color), (margin, top + i * line))


_worker: dict[str, Painter] = {}


def start_worker(width: int, height: int) -> None:
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    pygame.display.set_mode((1, 1), pygame.HIDDEN)
    _worker["painter"] = Painter(width, height)


def draw_frame(index: int, size: tuple[int, int] | None = None) -> bytes:
    frame = _worker["painter"].draw(index / FPS)
    if size:
        frame = pygame.transform.smoothscale(frame, size)
    return pygame.image.tobytes(frame, "RGB")


def open_pool(width: int, height: int):
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[name] = "1"
    return multiprocessing.get_context("spawn").Pool(WORKERS, start_worker, (width, height))


class Exporter:
    MODES = {
        "lossless": ("libx264rgb", "rgb24", ["-qp", "0", "-preset", "veryfast"]),
        "social": ("libx264", "yuv420p",
                   ["-crf", "18", "-preset", "medium", "-movflags", "+faststart"]),
    }

    def __init__(self, mode: str):
        import imageio.v2 as imageio
        codec, pixfmt, params = self.MODES[mode]
        script = Path(__file__).resolve()
        suffix = "" if mode == "social" else f"_{mode}"
        folder = script.parents[1] / VIDEO_FOLDER
        folder.mkdir(exist_ok=True)
        self.path = folder / f"{script.stem}{suffix}.mp4"
        self.temp = self.path.with_suffix(".part.mp4")
        self.writer = imageio.get_writer(str(self.temp), fps=FPS, codec=codec, quality=None,
                                         pixelformat=pixfmt, macro_block_size=2,
                                         ffmpeg_params=params)

    def add(self, frame: np.ndarray) -> None:
        self.writer.append_data(frame)

    def finish(self) -> None:
        self.writer.close()
        self.temp.replace(self.path)

    def cancel(self) -> None:
        self.writer.close()
        self.temp.unlink(missing_ok=True)


class Recorder:
    def __init__(self, pool, width: int, height: int, mode: str):
        self.pool, self.shape = pool, (height, width, 3)
        self.exporter = Exporter(mode)
        self.path = self.exporter.path
        self.total = round((INTRO_SECONDS + LOOP_SECONDS) * FPS)
        self.sent, self.done = 0, 0
        self.jobs = deque()

    def step(self, wait: bool) -> bool:
        while self.sent < self.total and len(self.jobs) < 3 * WORKERS:
            self.jobs.append(self.pool.apply_async(draw_frame, (self.sent,)))
            self.sent += 1
        if self.jobs and (wait or self.jobs[0].ready()):
            self.exporter.add(np.frombuffer(self.jobs.popleft().get(), np.uint8).reshape(self.shape))
            self.done += 1
        if self.done < self.total:
            return False
        self.exporter.finish()
        return True


def start_recorder(*values) -> Recorder:
    try:
        return Recorder(*values)
    except ImportError:
        raise SystemExit('Video kaydı için: py -m pip install "imageio[ffmpeg]"')
    except (OSError, RuntimeError) as err:
        raise SystemExit(f"Kayıt başlatılamadı: {err}")


def run_export(width: int, height: int, mode: str) -> None:
    print("Sahne hazırlanıyor. İlk kare 15-30 saniye sonra gelir, pencere açılmaz; kapatmayın.", flush=True)
    with open_pool(width, height) as pool:
        recorder = start_recorder(pool, width, height, mode)
        try:
            began, finished = 0.0, False
            while not finished:
                finished = recorder.step(wait=True)
                began = began or time.monotonic()
                left = (time.monotonic() - began) / recorder.done * (recorder.total - recorder.done)
                print(f"\rkare {recorder.done}/{recorder.total}, kalan yaklaşık {left:.0f} sn   ", end="", flush=True)
        except BaseException:
            recorder.exporter.cancel()
            raise
    print(f"\nKaydedildi: {recorder.path}")


def run_interactive(width: int, height: int) -> None:
    desk_w, desk_h = pygame.display.get_desktop_sizes()[0]
    fit = min(1.0, desk_w * 0.95 / width, desk_h * 0.88 / height)
    size = (round(width * fit), round(height * fit))
    window = pygame.display.set_mode(size)
    window.fill(BACKGROUND)
    loading_font = pygame.font.Font(pygame.font.match_font(FONT_NAMES), max(18, round(22 * fit)))
    loading_text = loading_font.render("Preparing the bouquet...", True, HUD_COLOR)
    window.blit(loading_text, (round(HUD_MARGIN * fit), size[1] - round(HUD_MARGIN * fit)))
    pygame.display.flip()
    title = Path(__file__).name
    total = round((INTRO_SECONDS + LOOP_SECONDS) * FPS)
    frames: list[pygame.Surface] = []
    clock = pygame.time.Clock()
    index, paused, playing, note = 0, False, False, "Shift+S: kaydet"
    recorder: Recorder | None = None
    print("Preparing frames. Playback starts as soon as the first frame is ready.")
    with open_pool(*size) as pool:
        jobs = [pool.apply_async(draw_frame, (i,)) for i in range(total)]
        began = 0.0
        try:
            while True:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        return
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            return
                        if event.key == pygame.K_SPACE:
                            paused = not paused
                        elif event.key == pygame.K_r:
                            index = 0
                        elif event.key == pygame.K_s and recorder is None:
                            recorder = start_recorder(pool, width, height, "social" if event.mod & pygame.KMOD_SHIFT else "lossless")
                while len(frames) < total and jobs[len(frames)].ready():
                    frames.append(pygame.image.frombytes(jobs[len(frames)].get(), size, "RGB"))
                    began = began or time.monotonic()
                ready = len(frames)
                if not playing and ready >= 2:
                    playing = True
                if recorder:
                    note = f"kaydediliyor %{100 * recorder.done // total}"
                    if recorder.step(wait=False):
                        note = f"kaydedildi: {recorder.path.name}"
                        print(f"Kaydedildi: {recorder.path}")
                        recorder = None
                state = note if ready == total else f"hazırlanıyor %{100 * ready // total}"
                pygame.display.set_caption(f"{title} - {state}")
                if frames:
                    shown = min(index, ready - 1) if playing else 0
                    window.blit(frames[shown], (0, 0))
                    if playing and not paused:
                        index = (shown + 1) % total
                if not playing:
                    window.fill(HUD_COLOR, (0, 0, size[0] * ready // total, 4))
                pygame.display.flip()
                clock.tick(FPS)
        finally:
            if recorder:
                recorder.exporter.cancel()
                print("Kayıt bitmeden pencere kapatıldı, video kaydedilmedi.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Işığı izleyen, akşam kapanıp yeniden açan saten kurdeleli papatya buketi")
    parser.add_argument("--scale", type=float, default=VIDEO_SCALE, help="tuval ölçeği (2 = 4K)")
    parser.add_argument("--export", choices=tuple(Exporter.MODES), help="tam döngüyü kaydet ve çık")
    args = parser.parse_args()
    if not 0.2 <= args.scale <= 4.0:
        parser.error("--scale 0.2 ile 4 arasında olmalı")
    width, height = (2 * round(v * args.scale / 2) for v in (WIDTH, HEIGHT))

    os.environ.setdefault("SDL_WINDOWS_DPI_AWARENESS", "permonitorv2")
    sys.dont_write_bytecode = True
    if args.export:
        run_export(width, height, args.export)
        return
    pygame.init()
    try:
        run_interactive(width, height)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
