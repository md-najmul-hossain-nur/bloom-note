from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
import pygame


WIDTH, HEIGHT = 1080, 1920
BACKGROUND = (0, 0, 0)
SEED = 23
VIEW_WIDTH = 1.0

FRAME_WIDTH = 736.0
CAMERA_CENTER = (368.0, 640.0)

# merkez, boyut, eğim, dönüş, kayma, yatma açısı (radyan), ipek dalgası açısı (radyan), iç parıltı
FLOWERS = (
    ((500, 288), 196.0, (-0.10, -0.58), 0.5, (-4.949, -1.608), -0.02506, 4.5696, 0.0394),
    ((207, 556), 180.0, (-0.42, -0.50), 2.1, (1.884, 3.973), 0.02329, 6.2696, -0.1386),
    ((528, 792), 206.0, (0.08, -0.16), 3.6, (3.047, -2.404), 0.00154, 1.6864, 0.0759),
)
PETAL_LAYERS = (
    (1.00, 7, 64, 108), (0.86, 7, 52, 92), (0.70, 8, 40, 74), (0.54, 8, 30, 54),
    (0.38, 7, 21, 32), (0.22, 6, 13, 8), (0.08, 4, 6, -18),
)
PETAL_WIDTH, PETAL_RUFFLE, PETAL_CUP = 0.47, 0.058, 0.16
PETAL_STRAY, PETAL_YAW, PETAL_NOTCH = (0.24, 0.13, 13.0), 0.62, 0.085
FOLD_SHADOW = 0.78
SUPERSAMPLE = 2

PETAL_LIGHT, CORE_LIGHT = 1.0, 0.52
RIM_WIDTH, RIM_LIGHT, RIM_FLOW = 1.5, 0.95, 0.55
RIM_ANGLE = 1.1424  # kenar parlaklığının yönü (radyan)
VEIL_LINES = 0.10

SILK = 5.0

THREADS = (
    (0, ((700, 395), (735, 400), (690, 455), (640, 458), (598, 432), (575, 380)), 16, 26, 0.9, 0, 1),
    (0, ((590, 500), (625, 520), (660, 480), (600, 440), (560, 400)), 9, 34, 0.5, 0, 0),
    (0, ((600, 215), (650, 232), (690, 190), (688, 128), (655, 172), (640, 215)), 10, 20, 0.9, 1, 1),
    (0, ((480, 150), (455, 100), (420, 80), (425, 125), (440, 160)), 10, 34, 0.6, 1, 0),
    (0, ((540, 170), (560, 110), (610, 78), (585, 130), (560, 180)), 14, 44, 0.5, 0, 0),
    (0, ((400, 180), (380, 140), (410, 128), (440, 165), (500, 180), (520, 130), (508, 110)), 10, 20, 0.8, 0, 1),
    (0, ((330, 260), (300, 220), (330, 175), (385, 190), (430, 240)), 9, 18, 0.7, 0, 1),
    (0, ((325, 330), (312, 365), (345, 400), (390, 418), (402, 455), (380, 490)), 12, 22, 1.0, 1, 1),
    (0, ((380, 375), (400, 425), (440, 440), (462, 500), (455, 560)), 16, 48, 0.5, 1, 0),
    (1, ((70, 640), (20, 600), (5, 560), (60, 552), (110, 590)), 12, 24, 0.9, 0, 1),
    (1, ((120, 650), (60, 690), (5, 690), (0, 645), (45, 620), (95, 640)), 14, 22, 1.1, 1, 1),
    (1, ((60, 520), (20, 500), (45, 455), (80, 470), (95, 510)), 8, 20, 0.5, 1, 0),
    (1, ((160, 450), (165, 400), (215, 385), (235, 420), (270, 440), (290, 395), (265, 365)), 14, 24, 1.0, 1, 1),
    (1, ((250, 390), (300, 350), (330, 400), (318, 445)), 10, 26, 0.7, 0, 1),
    (1, ((330, 520), (385, 500), (402, 455), (370, 430), (345, 470)), 11, 18, 0.9, 0, 1),
    (1, ((215, 400), (230, 340), (205, 300), (180, 340)), 12, 60, 0.35, 1, 0),
    (1, ((255, 615), (320, 650), (365, 600), (410, 575), (405, 545)), 12, 18, 0.9, 0, 1),
    (2, ((390, 712), (320, 735), (240, 748), (208, 715), (230, 670), (290, 640)), 20, 30, 1.2, 1, 1),
    (2, ((370, 835), (335, 795), (305, 830), (250, 800), (190, 760), (140, 775), (150, 830), (195, 850)), 18, 26, 1.1, 1, 1),
    (2, ((345, 800), (310, 870), (255, 880), (235, 820), (185, 795), (133, 800)), 12, 20, 0.8, 0, 1),
    (2, ((395, 860), (330, 830), (322, 880), (290, 930), (300, 960)), 16, 44, 0.6, 0, 0),
    (2, ((440, 860), (410, 800), (470, 890), (440, 960)), 10, 12, 0.8, 0, 1),
    (2, ((560, 960), (585, 1025), (630, 1030), (612, 990), (660, 960)), 10, 12, 0.9, 0, 1),
    (2, ((480, 560), (430, 548), (400, 590), (420, 640), (385, 690)), 12, 20, 0.8, 0, 1),
    (2, ((500, 560), (515, 490), (490, 440), (470, 500)), 16, 66, 0.35, 1, 0),
    (2, ((690, 690), (735, 650), (715, 610), (670, 650)), 9, 18, 0.45, 0, 0),
)
CURLS, CURL_STRANDS, CURL_SPREAD, CURL_LIGHT = 18, 11, 38.0, 0.75
THREAD_LIGHT, THREAD_FLOW, THREAD_WAVES = 1.05, 0.70, 1.2
THREAD_SWING = 8.0
THREAD_SHIFT = (0.2727, 0.8182)  # salınım ve parıltı desenlerinin iplik boyunca kayması
THREAD_FAN = 1.9

STEMS = (
    ((300, 1900), (292, 1500), (305, 1260), (350, 1050), (420, 820), (455, 560), (470, 420), (496, 305)),
    ((262, 1900), (262, 1500), (285, 1260), (318, 1080), (305, 860), (245, 680), (212, 575)),
    ((318, 1900), (300, 1500), (318, 1240), (350, 1060), (400, 930), (480, 840), (525, 800)),
)
STEM_WIDTH, STEM_LIGHT = 8.0, 0.75
LEAVES = (
    ((345, 1000), (318, 1070), (285, 1150), (276, 1196), 17.0),
    ((350, 1010), (300, 930), (240, 905), (158, 912), 24.0),
    ((330, 1190), (380, 1170), (420, 1120), (478, 1080), 17.0),
)
LEAF_LIGHT = 0.60
RISERS, RISER_WIDTH, RISER_LIGHT = 14, 17.0, 0.95

SPARKLES, SPARKLE_LIGHT, SPARKLE_SIZE = 70, 2.2, (9.0, 24.0)
SPARKLE_WIDTH = 1.1

SMOKE_LIGHT, SMOKE_REACH, SMOKE_LINES = 0.75, 0.15, (2, 6)
SMOKE_ANGLE = 4.5696  # sis damarlarının yönü (radyan)
HALO_LIGHT = 0.16

PETAL_SHADE, PETAL_DEEP = (74, 12, 46), (196, 48, 104)
PETAL_PINK, PETAL_PALE = (250, 108, 150), (255, 178, 200)
PETAL_PEACH, PETAL_CREAM = (255, 158, 128), (255, 220, 188)
RIM_COLOR, CORE_COLOR = (255, 212, 226), (255, 150, 96)
LIGHT_STEPS = (0.0, 0.20, 0.55, 1.05, 1.80, 3.00)
PINK_THREAD = ((0, 0, 0), (92, 26, 56), (206, 82, 130), (250, 150, 190), (255, 208, 228), (255, 246, 250))
COOL_THREAD = ((0, 0, 0), (62, 48, 66), (158, 132, 160), (222, 196, 218), (246, 232, 244), (255, 252, 255))
STEM_DARK, STEM_PALE = (22, 26, 14), (128, 122, 70)
LEAF_DARK, LEAF_PALE = (16, 30, 22), (112, 140, 104)
SMOKE_PINK, SMOKE_GREY = (140, 62, 96), (128, 112, 132)
HALO_COLOR, SPARKLE_COLOR = (150, 60, 96), (255, 240, 248)

CHAR_SIZE = 6.75
LINE_HEIGHT = 0.90
BOLD = True
CELL_SAMPLES = (3, 5)
CELL_FILL = 0.58
BRIGHTNESS = 1.22
SHARPNESS = 0.75
GLOW_TINT = 0.15
EDGE_CONTRAST, EDGE_SHARE = 0.09, 0.30
EDGE_FILL = 0.35
EDGE_LIGHT = 1.10
DARKEST_LETTER = 0.030
FONT_NAMES = "consolas,jetbrainsmono,couriernew,dejavusansmono,menlo,monospace"
HUD_SIZE, HUD_MARGIN = 26, 56
USERNAME = "diamondart.dev"
HUD_COLOR = (225, 225, 230)
HUD_DIM = (136, 108, 122)

BLOOM_SCALE = 4
BLOOM_RADII = (2, 7, 22)
BLOOM_GAINS = (0.2792, 0.2792, 0.3537)
BLOOM_THRESHOLD = 0.28
BLOOM_CEILING = 1.1
BLOOM_TINT = (1.0, 0.66, 0.86)

SMOKE_M, STEM_M, PETAL_M, THREAD_M, SPARK_M = range(5)
WORDS = {
    SMOKE_M: "mist",
    STEM_M: "stem",
    PETAL_M: "peonylightsilk",
    THREAD_M: "light",
    SPARK_M: "*+\u00b7",
}
EDGE_CHARS = "/\\|_-=()[]<>^v~'`\",.:;+*LJTYV7rjilcoxzbdpq"
LUMA = np.array([0.30, 0.59, 0.11], np.float32)
TAU = 2 * math.pi


def tone(color) -> np.ndarray:
    return np.array(color, np.float32) / 255.0


def smoothstep(low, high, value):
    t = np.clip((value - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mix(first, second, amount) -> np.ndarray:
    amount = np.asarray(amount, np.float32)
    return first + (second - first) * amount[..., None]


def spline(points, t: np.ndarray) -> np.ndarray:
    points = np.asarray(points, np.float32)
    padded = np.concatenate([2 * points[:1] - points[1:2], points, 2 * points[-1:] - points[-2:-1]])
    place = np.clip(t, 0.0, 1.0) * (len(points) - 1)
    index = np.minimum(place.astype(np.int64), len(points) - 2)
    f = (place - index).astype(np.float32)[..., None]
    a, b, c, d = (padded[index + k] for k in range(4))
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def even_path(points, step: float) -> np.ndarray:
    fine = spline(points, np.linspace(0, 1, 600))
    for _ in range(12):
        fine[1:-1] = 0.25 * fine[:-2] + 0.5 * fine[1:-1] + 0.25 * fine[2:]
    length = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(fine, axis=0).T))])
    place = np.linspace(0, length[-1], max(8, math.ceil(length[-1] / step)))
    return np.stack([np.interp(place, length, fine[:, 0]), np.interp(place, length, fine[:, 1])], -1).astype(np.float32)


def normals(path: np.ndarray) -> np.ndarray:
    along = np.gradient(path, axis=0)
    along = along / np.maximum(np.linalg.norm(along, axis=1, keepdims=True), 1e-6)
    return np.stack([-along[:, 1], along[:, 0]], -1)


def value_noise(x, y, seed: int) -> np.ndarray:
    table = np.random.default_rng(seed).random((64, 64)).astype(np.float32)
    column, row = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - column, y - row
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    corner = lambda i, j: table[(row + j) % 64, (column + i) % 64]
    return (corner(0, 0) * (1 - fx) + corner(1, 0) * fx) * (1 - fy) + (corner(0, 1) * (1 - fx) + corner(1, 1) * fx) * fy


def fbm(x, y, octaves: int, seed: int) -> np.ndarray:
    total = sum(value_noise(x * 2 ** i, y * 2 ** i, seed + i) * 0.5 ** i for i in range(octaves))
    return total / sum(0.5 ** i for i in range(octaves))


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


def unit(vector) -> np.ndarray:
    vector = np.asarray(vector, np.float32)
    return vector / np.linalg.norm(vector)


def facing(tilt, spin: float) -> np.ndarray:
    normal = unit((*tilt, 1.0))
    side = unit(np.cross((0.0, 1.0, 0.0), normal))
    up = np.cross(normal, side)
    c, s = math.cos(spin), math.sin(spin)
    return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]], np.float32) @ np.stack([side, up, normal]).astype(np.float32)


def surface_normals(place: np.ndarray) -> np.ndarray:
    normal = np.cross(np.gradient(place, axis=0), np.gradient(place, axis=1))
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-9)
    return normal * np.where(normal[..., 2:] < 0, -1.0, 1.0)


def gather(x, y, weight, width: int, height: int) -> np.ndarray:
    x, y = x - 0.5, y - 0.5
    column, row = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - column, y - row
    total = np.zeros(width * height, np.float64)
    for right, down in ((0, 0), (1, 0), (0, 1), (1, 1)):
        col, line = column + right, row + down
        inside = (col >= 0) & (col < width) & (line >= 0) & (line < height)
        part = weight * (fx if right else 1 - fx) * (fy if down else 1 - fy)
        total += np.bincount((line * width + col)[inside], part[inside], width * height)
    return total.astype(np.float32)


def ramp(light: np.ndarray, colors) -> np.ndarray:
    return np.stack([np.interp(light, LIGHT_STEPS, [tone(step)[i] for step in colors]) for i in range(3)], -1).astype(np.float32)


def petal_shape(s, v, size: float, layer: float, angles, wave):
    length = size * (0.46 + 0.54 * layer)
    ripple = np.sin(4.6 * v + wave[0]) + 0.6 * np.sin(10.5 * v + wave[1]) + 0.35 * np.sin(19 * v + wave[2])
    bend = np.radians(angles[0] + (angles[1] - angles[0]) * s ** 1.3) + 0.10 * np.sin(5 * s + wave[3]) * s
    step = length / (len(s) - 1) * (1 + PETAL_NOTCH * ripple * s ** 3)
    out = 0.05 * size + np.cumsum(np.sin(bend) * step, axis=0)
    rise = np.cumsum(np.cos(bend) * step, axis=0)
    tip = np.sqrt(np.clip(1 - ((s - 0.60) / 0.40) ** 2, 0, 1))
    base = 0.22 + 0.78 * np.sin(math.pi / 2 * np.clip(s / 0.60, 0, 1)) ** 1.1
    half = PETAL_WIDTH * length * (1.15 - 0.15 * layer) * np.where(s > 0.60, tip, base)
    edge = np.maximum(np.abs(v) ** 2.4, 0.8 * s ** 5)
    lift = half * PETAL_CUP * v ** 2 * (1.6 - layer) + size * PETAL_RUFFLE * (0.7 + 0.5 * layer) * ripple * edge * s
    lift = lift + 0.012 * size * np.sin(7 * v + 3 * s + wave[4]) * s
    border = np.minimum((1 - np.abs(v)) * half, (1 - s) * length)
    return np.stack([out - lift * np.cos(bend), half * v, rise + lift * np.sin(bend)], -1).astype(np.float32), border, half


def petal_color(s, v, layer: float, light, core, wave) -> np.ndarray:
    warm = np.clip(1.15 - 1.5 * layer + 0.25 * math.sin(wave[1]), 0, 1)
    body = mix(tone(PETAL_PINK), tone(PETAL_PEACH), np.array(0.75 * warm))
    pale = mix(tone(PETAL_PALE), tone(PETAL_CREAM), np.array(warm))
    color = mix(mix(tone(PETAL_DEEP), body, np.array(0.35 + 0.65 * warm)), body, smoothstep(0.15, 0.75, s))
    color = mix(color, pale, 0.75 * smoothstep(0.55, 1.0, s) * smoothstep(0.35, 0.95, light))
    vein = np.abs(np.sin(math.pi * (5.5 * v + 0.6 * np.sin(2.5 * s + wave[2]) * v))) ** 10
    color = color * (1 + 0.22 * vein * smoothstep(0.1, 0.5, s) * smoothstep(1.0, 0.8, s))[..., None]
    shade = mix(tone(PETAL_SHADE), color, smoothstep(0.0, 0.85, light))
    return shade * (0.42 + 0.78 * light)[..., None] + CORE_LIGHT * (core * (0.4 + 0.6 * s))[..., None] * tone(CORE_COLOR)


class Flower:
    def __init__(self, number: int, k: float):
        self.center, self.size, tilt, spin, self.shift, self.lean, self.swirl, self.glow = FLOWERS[number]
        self.detail = k
        self.reach = 1.42 * self.size
        self.side = math.ceil(2 * self.reach * self.detail)
        fine, scale = self.side * SUPERSAMPLE, self.detail * SUPERSAMPLE
        self.image = np.zeros((fine * fine, 7), np.float32)
        self.height = np.full(fine * fine, -np.inf, np.float32)
        self.top = np.empty(fine * fine, np.int64)
        self.lines = np.zeros(self.side * self.side, np.float32)
        rng, matrix = np.random.default_rng((SEED, 10, number)), facing(tilt, spin)
        for level, (layer, count, low, high) in enumerate(PETAL_LAYERS):
            for petal in range(count):
                around = TAU * (petal + 0.5 * (level % 2)) / count + 0.5 * level
                self._petal(rng.uniform(0, TAU, 6), rng.normal(0, 1, 4), layer, around, (low, high), matrix, scale)
        self._shade_folds(fine, scale * self.size / 200)
        image = self.image.reshape(self.side, SUPERSAMPLE, self.side, SUPERSAMPLE, 7).mean(axis=(1, 3))
        self.layers = np.concatenate([image, self.lines.reshape(self.side, self.side, 1)], -1).reshape(-1, 8)
        solid = self.layers[:, 3] > 0
        self.near = solid.copy()
        for step in (1, self.side, self.side + 1):
            self.near[:-step] |= solid[step:]
        self.image = self.height = self.top = self.lines = None

    def _petal(self, wave, chance, layer: float, around: float, spread, matrix, scale: float) -> None:
        size = self.size * (1 + PETAL_STRAY[1] * float(np.clip(chance[1], -1.4, 1.0)))
        angles = [wide + PETAL_STRAY[2] * chance[2] for wide in spread]
        length = size * (0.46 + 0.54 * layer)
        rows, columns = max(24, round(1.15 * length * scale)), max(24, round(2.6 * PETAL_WIDTH * length * scale))
        s, v = np.meshgrid(np.linspace(0, 1, rows, dtype=np.float32), np.linspace(-1, 1, columns, dtype=np.float32), indexing="ij")
        place, border, half = petal_shape(s, v, size, layer, angles, wave)
        place = self._yaw(place, PETAL_YAW * (1 - 0.6 * layer) * math.sin(wave[5]))
        turned = around + PETAL_STRAY[0] * (1.3 - 0.8 * layer) * chance[0]
        c, d = math.cos(turned), math.sin(turned)
        place = place @ np.array([[c, d, 0], [-d, c, 0], [0, 0, 1]], np.float32)
        core = np.exp(-(place[..., 0] ** 2 + place[..., 1] ** 2) / (0.34 * self.size) ** 2)
        place = place @ matrix
        light = np.clip(0.50 + 0.62 * (surface_normals(place) @ unit((-0.45, -0.70, 0.42))), 0, 1) ** 1.2
        light = np.clip(light * (0.92 + 0.14 * chance[3]) * (0.55 + 0.45 * smoothstep(0.0, 0.6, s)), 0, 1.15)
        gleam = np.clip((0.5 + 0.5 * np.sin(2.3 * v + wave[4])) ** 2 * (0.55 + 0.45 * np.sin(5.1 * v + wave[5])), 0, 1)
        rim = np.exp(-(border / RIM_WIDTH) ** 2) * (0.22 + 1.05 * gleam) * smoothstep(0.15, 0.45, s)
        paint = np.empty((*s.shape, 7), np.float32)
        paint[..., :3] = PETAL_LIGHT * petal_color(s, v, layer, light, core, wave)
        paint[..., 3] = 1
        paint[..., 4], paint[..., 5] = rim, rim * np.cos(wave[3] + 2.4 * v - RIM_ANGLE)
        paint[..., 6] = np.hypot(place[..., 0], place[..., 1]) / self.size
        area = length / rows * 2 * half / columns * self.detail ** 2
        self._cover(place.reshape(-1, 3), paint.reshape(-1, 7), area.ravel(), scale)

    @staticmethod
    def _yaw(place: np.ndarray, angle: float) -> np.ndarray:
        middle = place[len(place) // 2, place.shape[1] // 2, 0]
        c, s = math.cos(angle), math.sin(angle)
        out, across = place[..., 0] - middle, place[..., 1]
        return np.stack([middle + c * out - s * across, s * out + c * across, place[..., 2]], -1)

    def _cover(self, place, paint, area, scale: float) -> None:
        fine = self.side * SUPERSAMPLE
        cell = ((place[:, :2] + self.reach) * scale).astype(np.int64)
        inside = ((cell >= 0) & (cell < fine)).all(axis=1)
        place, paint, cell, area = place[inside], paint[inside], cell[inside], area[inside]
        coarse = cell[:, 1] // SUPERSAMPLE * self.side + cell[:, 0] // SUPERSAMPLE
        self.lines += np.bincount(coarse, paint[:, 4] * area, self.side ** 2).astype(np.float32)
        flat, order = cell[:, 1] * fine + cell[:, 0], np.argsort(place[:, 2], kind="stable")
        self.top[flat[order]] = order
        chosen = order[(self.top[flat[order]] == order) & (place[order, 2] >= self.height[flat[order]])]
        self.image[flat[chosen]], self.height[flat[chosen]] = paint[chosen], place[chosen, 2]

    def _shade_folds(self, fine: int, scale: float) -> None:
        filled = np.flatnonzero(np.isfinite(self.height))
        tall = self.height[filled] - self.height[filled].min()
        depth = np.zeros((fine, fine, 2), np.float32)
        depth.reshape(-1, 2)[filled] = np.stack([tall, np.ones_like(tall)], -1)
        dark = np.zeros(len(filled), np.float32)
        for radius, reach, weight in ((2.0, 9.0, 0.60), (7.0, 24.0, 0.70)):
            soft = soft_blur(depth, max(1, round(radius * scale))).reshape(-1, 2)[filled]
            dark += weight * np.clip((soft[:, 0] / np.maximum(soft[:, 1], 1e-3) - tall) / reach, 0, 1)
        dark = np.clip(dark, 0, 1)[:, None] * FOLD_SHADOW
        self.image[filled, :3] *= 1 - dark * np.array([0.78, 1.0, 0.86], np.float32)

    def sample(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        x = np.clip((x + self.reach) * self.detail - 0.5, 0, self.side - 1.01).ravel()
        y = np.clip((y + self.reach) * self.detail - 0.5, 0, self.side - 1.01).ravel()
        column, row = x.astype(np.int64), y.astype(np.int64)
        flat = row * self.side + column
        seen = np.flatnonzero(self.near[flat])
        flat, fx, fy = flat[seen], (x - column)[seen, None].astype(np.float32), (y - row)[seen, None].astype(np.float32)
        upper = self.layers[flat] * (1 - fx) + self.layers[flat + 1] * fx
        lower = self.layers[flat + self.side] * (1 - fx) + self.layers[flat + self.side + 1] * fx
        return seen, upper * (1 - fy) + lower * fy


def silk(x, y, size: float, swirl: float):
    far = np.clip(np.hypot(x, y) / size, 0, 1.4) ** 2
    return (SILK * far * np.sin(swirl + 3.1 * y / size + 1.2 * x / size),
            SILK * far * np.sin(swirl + 2.8 * x / size - 1.4 * y / size + 1.9))


def flower_pose(owner: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    center = np.array([flower[0] for flower in FLOWERS], np.float32)[owner]
    shift = np.array([flower[4] for flower in FLOWERS], np.float32)[owner]
    return center, shift, np.array([flower[5] for flower in FLOWERS], np.float32)[owner]


class Threads:
    def __init__(self, k: float):
        self.k, parts = k, []
        rng = np.random.default_rng((SEED, 2))
        for bundle in self._bundles(rng):
            parts += self._strands(rng, *bundle)
        place, self.weight, owner, self.cool, self.front = (np.concatenate(part) for part in zip(*parts))
        center, shift, lean = flower_pose(owner)
        x, y = (place - center).T
        self.place = place + np.stack([-lean * y, lean * x], -1) + shift

    @staticmethod
    def _bundles(rng):
        for owner, points, count, spread, light, cool, front in THREADS:
            rng.random()  # rastgele sayı sırası desenin parçası
            yield owner, points, count, spread, light, cool, front
        for owner, (center, size, *_) in enumerate(FLOWERS):
            for number in range(CURLS):
                angle, spin = TAU * (number + rng.uniform(0, 1)) / CURLS, rng.choice((-1, 1))
                place = np.array(center) + size * rng.uniform(0.62, 0.98) * np.array([math.cos(angle), 0.88 * math.sin(angle)])
                heading, bend = angle + spin * rng.uniform(0.5, 1.2), rng.uniform(1.2, 3.4)
                points, wave, length = [place], rng.uniform(0, TAU), size * rng.uniform(0.55, 1.25)
                for step in range(9):
                    heading += spin * bend * (0.16 + 0.28 * (step / 9) ** 2) + 0.35 * math.sin(0.9 * step + wave)
                    place = place + length / 9 * np.array([math.cos(heading), math.sin(heading)])
                    points.append(place)
                spread, light = CURL_SPREAD * rng.uniform(0.6, 1.6), CURL_LIGHT * rng.uniform(0.5, 1.2)
                cool, front = rng.random(2) < (0.35, 0.6)
                rng.random()  # rastgele sayı sırası desenin parçası
                yield owner, points, CURL_STRANDS, spread, light, cool, front

    def _strands(self, rng, owner, points, count, spread, light, cool, front):
        path = even_path(points, 0.75 / self.k)
        side, u = normals(path), np.linspace(0, 1, len(path), dtype=np.float32)
        lean, twist, wave = rng.uniform(0, TAU), rng.uniform(0.5, 1.1), rng.random()
        for number in range(count):
            spot = 2 * (number + rng.uniform(0.1, 0.9)) / count - 1
            opened = (0.18 + 0.82 * smoothstep(0.05, 0.8, u)) * np.cos(lean + math.pi * twist * u + 0.5 * spot)
            stray = 0.14 * np.sin(TAU * rng.uniform(0.5, 1.2) * u + rng.uniform(0, TAU))
            first, last = rng.uniform(-0.05, 0.16), rng.uniform(0.72, 1.05)
            fade = smoothstep(first, first + 0.14, u) * smoothstep(last, last - 0.28, u)
            bright = 1.5 if number % 5 == 0 else rng.uniform(0.25, 0.85)
            strength = THREAD_LIGHT * light * bright * fade * 0.75
            rng.random()  # rastgele sayı sırası desenin parçası; kaldırılırsa kıvrımlar değişir
            offset = wave + 0.12 * spot
            swing = THREAD_SWING * (0.25 + 0.75 * u) * np.sin(TAU * (THREAD_WAVES * u + offset + THREAD_SHIFT[0]))
            flow = (0.5 + 0.5 * np.cos(TAU * (1.2 * u + offset + THREAD_SHIFT[1]))) ** 3
            strength = strength * (1 - 0.5 * THREAD_FLOW + 1.5 * THREAD_FLOW * flow)
            yield (path + side * (0.5 * THREAD_FAN * spread * (spot * opened + stray) + swing)[:, None], strength.astype(np.float32),
                   np.full(len(u), owner, np.int64), np.full(len(u), bool(cool)), np.full(len(u), bool(front)))


class Greenery:
    def __init__(self, k: float):
        self.k, parts = k, []
        self.paths = [even_path(points, 0.75 / k) for points in STEMS]
        for owner, path in enumerate(self.paths):
            columns = max(4, round(STEM_WIDTH * k / 0.6))
            v = np.linspace(-1, 1, columns, dtype=np.float32)
            place = path[:, None] + normals(path)[:, None] * (0.5 * STEM_WIDTH * v)[None, :, None]
            lit = np.exp(-((v + 0.45) / 0.35) ** 2) + 0.5 * np.exp(-((v - 0.9) / 0.15) ** 2)
            color = np.broadcast_to(STEM_LIGHT * mix(tone(STEM_DARK), tone(STEM_PALE), lit), (*place.shape[:2], 3))
            parts.append(self._part(place, color, 0.75 * STEM_WIDTH * k / columns, owner))
        for *points, width in LEAVES:
            path = even_path(points, 0.75 / k)
            columns = max(8, round(2 * width * k / 0.6))
            s, v = np.meshgrid(np.linspace(0, 1, len(path), dtype=np.float32), np.linspace(-1, 1, columns, dtype=np.float32), indexing="ij")
            half = width * np.clip(np.sin(math.pi * s ** 0.85), 0, 1) ** 0.8
            place = path[:, None] + normals(path)[:, None] * (half * v)[..., None]
            rib = np.exp(-(v / 0.07) ** 2) + 0.35 * np.abs(np.sin(math.pi * (9 * s - 2.2 * np.abs(v)))) ** 14
            edge = np.exp(-((1 - np.abs(v)) * half / 1.4) ** 2)
            lit = 0.12 + 0.22 * (v < 0) + 0.45 * rib + 0.75 * edge
            parts.append(self._part(place, LEAF_LIGHT * mix(tone(LEAF_DARK), tone(LEAF_PALE), lit), 0.75 * 2 * half * k / columns, 2))
        place, self.color, owner = (np.concatenate(part) for part in zip(*parts))
        self.place = self._sway(place, owner)
        self._risers(np.random.default_rng((SEED, 3)))

    @staticmethod
    def _part(place, color, area, owner: int):
        shape = place.shape[:2]
        paint = color * np.broadcast_to(area, shape)[..., None]
        return place.reshape(-1, 2).astype(np.float32), paint.reshape(-1, 3).astype(np.float32), np.full(shape[0] * shape[1], owner)

    def _risers(self, rng) -> None:
        parts = []
        for owner, path in enumerate(self.paths):
            side, u = normals(path), np.linspace(0, 1, len(path), dtype=np.float32)
            for _ in range(RISERS):
                angle = TAU * (rng.uniform(1.5, 3.5) * u + rng.random())
                offset = RISER_WIDTH * rng.uniform(0.3, 1.0) * np.sin(angle) * (0.6 + 0.8 * u)
                strength = RISER_LIGHT * rng.uniform(0.2, 1.0) * (0.55 + 0.45 * np.cos(angle)) * smoothstep(1.0, 0.96, u) * 0.75
                rise = (0.5 + 0.5 * np.cos(TAU * (2.5 * u + rng.random()))) ** 8
                parts.append((path + side * offset[:, None], strength * 0.3 * (0.7 + 2.4 * rise), np.full(len(u), owner)))
        place, self.riser_weight, owner = (np.concatenate(part) for part in zip(*parts))
        self.riser_place = self._sway(place, owner)

    @staticmethod
    def _sway(place, owner) -> np.ndarray:
        _, shift, _ = flower_pose(owner)
        return place + shift * np.clip((1300 - place[:, 1:]) / 600, 0, 1) ** 2


def mist(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    u, w = x / FRAME_WIDTH + 3, y / FRAME_WIDTH + 3
    first, second = fbm(u * 1.6, w * 1.6, 4, 21), fbm(u * 1.6 + 5.2, w * 1.6 + 1.3, 4, 23)
    wide = fbm(u * 1.5 + 1.4 * first, w * 1.1 + 1.2 * second, 4, 25)
    thin = fbm(u * 2.2 + 1.6 * second, w * 1.2 - 0.8 * first + 2, 4, 29)
    along, across = fbm(u * 2, w * 2, 3, 31) - 0.5, fbm(u * 2 + 3.3, w * 2, 3, 37) - 0.5
    aura = np.zeros(x.shape, np.float32)
    for (left, top), size, *_ in FLOWERS:
        far = np.maximum(np.hypot(x - left + 0.12 * size, y - top + 0.10 * size) - 0.70 * size, 0)
        aura += np.exp(-far ** 2 / (2 * (SMOKE_REACH * FRAME_WIDTH) ** 2))
    aura = np.clip(aura, 0, 1.25)
    color = mix(tone(SMOKE_PINK), tone(SMOKE_GREY), smoothstep(0.38, 0.62, fbm(u * 1.8 + 9, w * 1.8, 3, 43)))
    c, s = math.cos(SMOKE_ANGLE), math.sin(SMOKE_ANGLE)
    veil = 0.5 + 0.5 * np.cos(TAU * SMOKE_LINES[0] * wide + 1.6 * (along * c + across * s) - SMOKE_ANGLE)
    wisp = (0.5 + 0.5 * np.cos(TAU * SMOKE_LINES[1] * thin + 1.4 * (across * c - along * s) - 2 * SMOKE_ANGLE)) ** 5
    strength = SMOKE_LIGHT * aura ** 1.6 * (0.12 + 0.55 * veil ** 2 + 0.40 * wisp * veil)
    halo = HALO_LIGHT * aura[..., None] ** 2 * tone(HALO_COLOR)
    return (color * strength[..., None] + halo).astype(np.float32)


class Scene:
    def __init__(self, width: int, height: int):
        self.width, self.height = width, height
        self.k = width / (FRAME_WIDTH * VIEW_WIDTH)
        self.flowers = [Flower(number, self.k) for number in range(len(FLOWERS))]
        self.threads, self.greenery = Threads(self.k), Greenery(self.k)
        rows, columns = math.ceil(height / CELL_SAMPLES[1]), math.ceil(width / CELL_SAMPLES[0])
        x = ((np.arange(columns) + 0.5) * CELL_SAMPLES[0] - width / 2) / self.k + CAMERA_CENTER[0]
        y = ((np.arange(rows) + 0.5) * CELL_SAMPLES[1] - height / 2) / self.k + CAMERA_CENTER[1]
        self.mist = mist(*np.meshgrid(x.astype(np.float32), y.astype(np.float32)))
        rng = np.random.default_rng((SEED, 5))
        owner = rng.integers(0, len(FLOWERS), SPARKLES)
        angle, far = rng.uniform(0, TAU, SPARKLES), rng.uniform(0.35, 1.45, SPARKLES)
        far = far * np.array([flower[1] for flower in FLOWERS])[owner]
        center = np.array([flower[0] for flower in FLOWERS])[owner]
        self.sparkle_place = center + far[:, None] * np.stack([np.cos(angle), 0.9 * np.sin(angle)], -1)
        self.sparkle_light = (0.5 + 0.5 * np.cos(TAU * rng.random(SPARKLES))) ** 7
        self.sparkle_size = rng.uniform(*SPARKLE_SIZE, SPARKLES)

    def project(self, place: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        return ((place[:, 0] - CAMERA_CENTER[0]) * self.k + self.width / 2, (place[:, 1] - CAMERA_CENTER[1]) * self.k + self.height / 2)

    def _gather(self, place: np.ndarray, weight: np.ndarray) -> np.ndarray:
        return gather(*self.project(place), weight, self.width, self.height)

    def render(self) -> tuple[np.ndarray, np.ndarray]:
        mist = np.repeat(np.repeat(self.mist, CELL_SAMPLES[1], 0)[:self.height], CELL_SAMPLES[0], 1)[:, :self.width]
        greenery, threads = self.greenery, self.threads
        green = np.stack([self._gather(greenery.place, greenery.color[:, i]) for i in range(3)], -1)
        self.image = mist.reshape(-1, 3) + green
        self.kind = np.where(green.max(axis=1) > 0.05, STEM_M, SMOKE_M).astype(np.uint8)
        place, weight, cool, front = threads.place, threads.weight, threads.cool, threads.front
        self._glow_lines(place, weight, cool, ~front, (greenery.riser_place, greenery.riser_weight))
        for flower in self.flowers:
            self._flower(flower)
        self._glow_lines(place, weight, cool, front)
        self._sparkle()
        return self.image.reshape(self.height, self.width, 3), self.kind.reshape(self.height, self.width)

    def _glow_lines(self, place, weight, cool, chosen, extra=None) -> None:
        pink, pale = chosen & ~cool, chosen & cool
        warm, cold = self._gather(place[pink], weight[pink]), self._gather(place[pale], weight[pale])
        if extra:
            warm = warm + self._gather(*extra)
        light = warm + cold
        self.image = self.image * np.clip(1 - 0.35 * light, 0.35, 1)[:, None] + ramp(warm, PINK_THREAD) + ramp(cold, COOL_THREAD)
        self.kind[light > 0.12] = THREAD_M

    def _flower(self, flower: Flower) -> None:
        center = np.array(flower.center, np.float32) + np.array(flower.shift, np.float32)
        (left, right), (top, bottom) = self.project(center[None] + flower.reach * np.array([[-1], [1]], np.float32))
        left, right = max(0, int(left)), min(self.width, int(right) + 1)
        top, bottom = max(0, int(top)), min(self.height, int(bottom) + 1)
        x = (np.arange(left, right, dtype=np.float32) + 0.5 - self.width / 2) / self.k + CAMERA_CENTER[0] - center[0]
        y = (np.arange(top, bottom, dtype=np.float32) + 0.5 - self.height / 2) / self.k + CAMERA_CENTER[1] - center[1]
        x, y = np.meshgrid(x, y)
        x, y = x + flower.lean * y, y - flower.lean * x
        dx, dy = silk(x, y, flower.size, flower.swirl)
        seen, data = flower.sample(x - dx, y - dy)
        target = (np.arange(top, bottom)[:, None] * self.width + np.arange(left, right)).ravel()[seen]
        self._light_petals(target, data, flower.glow)

    def _light_petals(self, target, data, glow: float) -> None:
        alpha = data[:, 3]
        far = data[:, 6] / np.maximum(alpha, 1e-3)
        rim = np.maximum(data[:, 4] * (1 - 0.5 * RIM_FLOW) + 1.3 * RIM_FLOW * data[:, 5], 0.1 * data[:, 4])
        body = data[:, :3] * (1 + glow * (0.5 + 1.6 * np.exp(-(far / 0.42) ** 2)))[:, None]
        lines = RIM_LIGHT * rim + data[:, 7] * VEIL_LINES
        cover = alpha * 0.96
        self.image[target] = self.image[target] * (1 - cover)[:, None] + body + lines[:, None] * tone(RIM_COLOR)
        self.kind[target[alpha > 0.35]] = PETAL_M

    def _star(self, x: float, y: float, size: float, light: float, color: np.ndarray) -> None:
        arm = size * self.k
        reach = math.ceil(1.5 * arm)
        left, right = max(0, int(x) - reach), min(self.width, int(x) + reach + 1)
        top, bottom = max(0, int(y) - reach), min(self.height, int(y) + reach + 1)
        if left >= right or top >= bottom or light < 0.03:
            return
        dx = np.abs(np.arange(left, right) + 0.5 - x)[None]
        dy = np.abs(np.arange(top, bottom) + 0.5 - y)[:, None]
        thin = max(0.6, SPARKLE_WIDTH * self.k)
        star = np.exp(-(dy / thin) ** 2 - (dx / (0.55 * arm)) ** 2) + np.exp(-(dx / thin) ** 2 - (dy / (0.55 * arm)) ** 2)
        star = (light * (star + 0.9 * np.exp(-(dx ** 2 + dy ** 2) / (2.8 * self.k) ** 2))).ravel().astype(np.float32)
        target = (np.arange(top, bottom)[:, None] * self.width + np.arange(left, right)).ravel()
        self.image[target] += star[:, None] * color
        self.kind[target[star > 0.35]] = SPARK_M

    def _sparkle(self) -> None:
        x, y = self.project(self.sparkle_place)
        light = self.sparkle_light
        for i in np.flatnonzero(light > 0.03):
            self._star(x[i], y[i], self.sparkle_size[i] * (0.45 + 0.55 * light[i]), SPARKLE_LIGHT * float(light[i]), tone(SPARKLE_COLOR))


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
        color = color * BRIGHTNESS
        peak = np.maximum(color.max(axis=-1, keepdims=True), 1e-6)
        shown = np.where(peak > 0.75, 1 - 0.25 * np.exp(-(np.maximum(peak, 0.75) - 0.75) / 0.25), peak)
        soft = np.where(color > 0.75, 1 - 0.25 * np.exp(-(np.maximum(color, 0.75) - 0.75) / 0.25), color)
        return 0.5 * (color * (shown / peak) + soft)

    def _layer(self, color: np.ndarray) -> pygame.Surface:
        pixels = (np.clip(color, 0, 1) * 255 + 0.5).astype(np.uint8).transpose(1, 0, 2)
        return pygame.transform.scale(pygame.surfarray.make_surface(pixels), self.grid_size).convert(self.canvas)

    def draw(self) -> pygame.Surface:
        image, kind = self.scene.render()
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
        self._draw_hud(int((char != self.blank).sum()))
        return self.canvas

    def _draw_hud(self, letters: int) -> None:
        font, margin = self.hud_font, round(HUD_MARGIN * self.k)
        line = round(font.get_linesize() * 1.25)
        lines = ((USERNAME, HUD_COLOR),
                 ("bloom 100%   glow 100%", HUD_DIM),
                 (f"letters {letters:,}", HUD_DIM))
        top = self.size[1] - margin - line * len(lines)
        for i, (text, color) in enumerate(lines):
            self.canvas.blit(font.render(text, True, color), (margin, top + i * line))


def show(image: pygame.Surface) -> None:
    desk_w, desk_h = pygame.display.get_desktop_sizes()[0]
    fit = min(1.0, desk_w * 0.95 / image.get_width(), desk_h * 0.88 / image.get_height())
    size = (round(image.get_width() * fit), round(image.get_height() * fit))
    window = pygame.display.set_mode(size)
    window.blit(pygame.transform.smoothscale(image, size), (0, 0))
    pygame.display.flip()
    while True:
        event = pygame.event.wait()
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            return


def main() -> None:
    os.environ.setdefault("SDL_WINDOWS_DPI_AWARENESS", "permonitorv2")
    pygame.init()
    try:
        pygame.display.set_mode((1, 1), pygame.HIDDEN)
        print("Görsel çiziliyor...")
        image = Painter(WIDTH, HEIGHT).draw()
        path = Path(__file__).with_suffix(".png")
        pygame.image.save(image, str(path))
        print(f"Kaydedildi: {path}")
        pygame.display.set_caption(f"{path.name} - kapatmak için Esc")
        show(image)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
