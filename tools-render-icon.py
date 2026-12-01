"""Renders the Fleetboard home-screen icon: the NOLS Rocky Mountain mark in glossy #D46300 on clear, reflective glass.

The logo's exact shape comes from the alpha channel of Tim's PNG. Everything is drawn at 2048 px and scaled down.
Usage: python3 render.py <logo.png> <outdir>
"""
import sys, os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt

S = 2048
ORANGE = np.array([212, 99, 0]) / 255.0          # #D46300, sampled from the logo file


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def squircle(size, r=0.2237):
    """iOS-style rounded square mask (what the home screen clips to), anti-aliased."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) + 0.5
    c = size / 2
    u, v = np.abs(x - c) / c, np.abs(y - c) / c
    # superellipse n=5 approximates Apple's continuous corners
    n = 5.0
    d = (u ** n + v ** n) ** (1 / n)
    return np.clip((1 - d) * size / 2 + 0.5, 0, 1)


def logo_mask(path, crop_bottom, height_frac, center_y):
    a = np.array(Image.open(path).convert('RGBA'))[..., 3]
    ys, xs = np.where(a > 8)
    x0, x1, y0 = xs.min(), xs.max() + 1, ys.min()
    y1 = crop_bottom if crop_bottom else ys.max() + 1
    a = a[y0:y1, x0:x1]
    h = int(S * height_frac)
    w = int(round(a.shape[1] * h / a.shape[0]))
    small = np.array(Image.fromarray(a).resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
    m = np.zeros((S, S), np.float32)
    top = int(S * center_y - h / 2)
    left = (S - w) // 2 + int(S * 0.012)          # the lockup is weighted left; nudge for optical balance
    m[top:top + h, left:left + w] = small
    return m


def shade_logo(m):
    """Glossy bevel: a height map from the mask, lit from the top left, with sharp highlights."""
    H = gaussian_filter(m, S * 0.0055)
    gy, gx = np.gradient(H)
    k = S * 0.0065
    nx, ny, nz = -gx * k, -gy * k, np.ones_like(H)
    nl = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    nx, ny, nz = nx / nl, ny / nl, nz / nl
    L = np.array([-0.55, -0.75, 0.62]); L /= np.linalg.norm(L)
    V = np.array([0, 0, 1.0])
    Hh = (L + V); Hh /= np.linalg.norm(Hh)
    ndl = nx * L[0] + ny * L[1] + nz * L[2]
    ndh = np.clip(nx * Hh[0] + ny * Hh[1] + nz * Hh[2], 0, 1)
    flat = L[2]
    light = 0.62 + 0.38 * ndl / flat                    # = 1.0 on the flat face, so the face stays #D46300
    col = ORANGE[None, None, :] * light[..., None]
    # a gentle top-to-bottom tone inside the shape (glass catches more light at the top)
    yy = np.linspace(0, 1, S)[:, None, None]
    col = col * (1.03 - 0.06 * yy)
    spec = ndh ** 90 * 1.1 + ndh ** 18 * 0.18
    flat_spec = Hh[2] ** 90 * 1.1 + Hh[2] ** 18 * 0.18
    spec = np.clip(spec - flat_spec, 0, None)           # highlights only where the bevel turns toward the light
    col = col + spec[..., None]
    # inner rim light along every edge (thin, bright): reads as polished glass edges
    edge = np.clip(m - gaussian_filter(m, S * 0.0025), 0, 1)
    col = col + edge[..., None] * 0.35
    return np.clip(col, 0, 1)


def glass_background(mask_icon):
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S
    # clear glass: cool, almost white, slightly deeper toward the bottom
    top, bot = np.array([0.935, 0.955, 0.972]), np.array([0.775, 0.815, 0.855])
    bg = top[None, None, :] * (1 - y[..., None]) + bot[None, None, :] * y[..., None]
    # light passing through orange glass: a soft warm caustic under the mark
    glow = np.exp(-(((x - 0.53) / 0.30) ** 2 + ((y - 0.62) / 0.24) ** 2))
    bg = bg * (1 - 0.10 * glow[..., None]) + ORANGE[None, None, :] * 0.10 * glow[..., None]
    # faint frost so it reads as glass, not paper
    rng = np.random.default_rng(7)
    frost = gaussian_filter(rng.standard_normal((S, S)).astype(np.float32), 1.2) * 0.010
    bg = bg + frost[..., None]
    return bg


def smoked_background():
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S
    top, bot = np.array([0.20, 0.225, 0.255]), np.array([0.065, 0.075, 0.09])
    bg = top[None, None, :] * (1 - y[..., None]) + bot[None, None, :] * y[..., None]
    # what's behind the glass, blurred and dim: a sky and two ridgelines
    sky = np.array([0.30, 0.40, 0.55]) * (1 - y[..., None]) + np.array([0.55, 0.38, 0.30]) * y[..., None]
    r1 = 0.66 + 0.06 * np.sin(x * 6.0 + 0.4) + 0.025 * np.sin(x * 15)
    r2 = 0.78 + 0.05 * np.sin(x * 4.0 + 2.0)
    scene = np.where((y > r1)[..., None], np.array([0.10, 0.12, 0.16]), sky)
    scene = np.where((y > r2)[..., None], np.array([0.05, 0.06, 0.08]), scene)
    scene = np.stack([gaussian_filter(scene[..., c], S * 0.022) for c in range(3)], -1)
    bg = bg * 0.72 + scene * 0.28
    rng = np.random.default_rng(7)
    frost = gaussian_filter(rng.standard_normal((S, S)).astype(np.float32), 1.2) * 0.008
    return bg + frost[..., None]


def reflections_smoked(img, logo):
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S
    # curved reflection across the top of the glass
    curve = 0.44 + 0.10 * np.cos((x - 0.15) * 2.4)
    top_sheen = smooth((curve - y) / 0.40) * 0.26 * smooth((curve - y) / 0.010) + smooth((curve - y) / 0.010) * 0.05
    # window streaks
    d = (x * 0.80 + y * 0.60)
    streak = np.zeros_like(d)                                      # no streaks (Tim, Dec 1)
    sheen = np.clip(top_sheen + streak, 0, 0.8) * (1 - 0.80 * logo)
    img = img * (1 - sheen[..., None]) + sheen[..., None]
    # thick glass edge: a bright bevel at the top left, a light-catching line along the bottom right
    dbox = np.minimum(np.minimum(x, y), np.minimum(1 - x, 1 - y))
    side = np.clip((-(x - 0.5) - (y - 0.5)) * 1.4, -1, 1)
    bevel = np.exp(-dbox / 0.028)
    bright = bevel * (0.10 + 0.55 * np.clip(side, 0, 1))
    img = img * (1 - bright[..., None]) + bright[..., None]
    inner = np.exp(-((dbox - 0.040) / 0.010) ** 2)                 # the inner edge of the glass slab
    img = img * (1 - (inner * 0.25 * np.clip(side, 0, 1))[..., None]) + (inner * 0.25 * np.clip(side, 0, 1))[..., None]
    low = np.exp(-((dbox - 0.022) / 0.009) ** 2) * np.clip(-side, 0, 1)
    warm = np.array([1.0, 0.72, 0.45])                             # the mark's orange light caught in the bottom edge
    img = img * (1 - (low * 0.45)[..., None]) + (low * 0.45)[..., None] * warm[None, None, :]
    return np.clip(img, 0, 1)


def reflections(img, mask_icon, logo):
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S
    # 1) big curved reflection over the top of the glass (both the glass and the mark)
    curve = 0.46 + 0.10 * np.cos((x - 0.15) * 2.4)
    top_sheen = smooth((curve - y) / 0.42) * 0.36 * smooth((curve - y) / 0.012)
    # 2) a thin diagonal streak, like a window caught in the glass
    d = (x * 0.80 + y * 0.60)
    streak = np.exp(-((d - 0.36) / 0.018) ** 2) * 0.30 + np.exp(-((d - 0.43) / 0.007) ** 2) * 0.22
    streak *= smooth((0.9 - y) / 0.5)
    sheen = np.clip(top_sheen + streak, 0, 0.75) * (1 - 0.55 * logo)
    img = img * (1 - sheen[..., None]) + sheen[..., None]
    # 3) glass thickness at the rim, drawn from the square's edges so it suits any corner shape the phone clips to
    dbox = np.minimum(np.minimum(x, y), np.minimum(1 - x, 1 - y))
    side = np.clip((-(x - 0.5) - (y - 0.5)) * 1.4, -1, 1)       # +1 top left, -1 bottom right
    rim = np.exp(-dbox / 0.035)
    bright = rim * (0.25 + 0.55 * np.clip(side, 0, 1))
    dark = rim * np.clip(-side, 0, 1) * 0.16
    img = img * (1 - bright[..., None]) + bright[..., None]
    img = img * (1 - dark[..., None])
    # light caught along the bottom edge of the glass
    lower = np.clip(-side, 0, 1) * np.exp(-((dbox - 0.030) / 0.012) ** 2) * 0.30
    img = img * (1 - lower[..., None]) + lower[..., None]
    return np.clip(img, 0, 1)


def render(logo_path, crop_bottom, height_frac, center_y, style='clear'):
    icon_mask = squircle(S)
    m = logo_mask(logo_path, crop_bottom, height_frac, center_y)
    if style == 'smoked':
        bg = smoked_background()
        # the mark glows through the dark glass
        glow = gaussian_filter(m, S * 0.05)
        bg = bg + ORANGE[None, None, :] * 0.28 * glow[..., None]
        caustic = gaussian_filter(np.roll(m, int(S * 0.035), axis=0), S * 0.03)
        bg = bg + ORANGE[None, None, :] * 0.22 * caustic[..., None]
        col = shade_logo(m)
        img = bg * (1 - m[..., None]) + col * m[..., None]
        return reflections_smoked(img, m), icon_mask
    bg = glass_background(icon_mask)
    # shadow and coloured light thrown through the mark onto the glass
    sh = gaussian_filter(np.roll(m, int(S * 0.014), axis=0), S * 0.012)
    bg = bg * (1 - 0.22 * sh[..., None]) + np.array([0.35, 0.15, 0.02])[None, None, :] * 0.22 * sh[..., None]
    caustic = gaussian_filter(np.roll(m, int(S * 0.04), axis=0), S * 0.035)
    bg = bg * (1 - 0.18 * caustic[..., None]) + ORANGE[None, None, :] * 0.18 * caustic[..., None] * 1.25
    col = shade_logo(m)
    img = bg * (1 - m[..., None]) + col * m[..., None]
    img = reflections(img, icon_mask, m)
    return img, icon_mask


def save(img, mask, outdir, name, sizes, rounded):
    rgb = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    full = Image.fromarray(rgb, 'RGB')
    if rounded:
        a = (mask * 255 + 0.5).astype(np.uint8)
        full = Image.fromarray(np.dstack([rgb, a]), 'RGBA')
    for s in sizes:
        full.resize((s, s), Image.LANCZOS).save(os.path.join(outdir, f'{name}-{s}.png'), optimize=True)


if __name__ == '__main__':
    logo, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    variants = {
        # 3.2.1: smoked glass, bigger mark, no streaks (Tim, Dec 1 2026)
        'icon':     dict(crop_bottom=1212, height_frac=0.68, center_y=0.505, style='smoked'),
        # Android may crop to a circle: keep the mark inside the middle 80%
        'maskable': dict(crop_bottom=1212, height_frac=0.52, center_y=0.505, style='smoked'),
    }
    for name, v in variants.items():
        img, mask = render(logo, **v)
        # square, full-bleed: iOS and Android round the corners themselves
        save(img, mask, out, name, [1024, 512, 192, 180, 64, 32] if name == 'icon' else [512, 192], rounded=False)
    print('done')
