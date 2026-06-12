#!/usr/bin/env python3
"""Genera las imágenes de simulación del eclipse del 12-08-2026
desde 39.550382, -1.437957 (mirador del embalse de Contreras).
Usa los datos calculados por calcular_eclipse.py (eclipse_datos.json).
"""
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon

with open('eclipse_datos.json') as f:
    D = json.load(f)
TAB = {r['hora'][:5]: r for r in D['tabla']}

# fila sintética para el instante exacto del máximo (20:33:11)
T33 = dict(TAB['20:30'])
T33.update(hora='20:33:11', alt=D['maximo']['alt'], az=D['maximo']['az'],
           obs=D['maximo']['oscurecimiento'], mag=D['maximo']['magnitud'],
           sep=0.517 / 60.0)  # separación en el máximo: 0.517'

SUN_RGB = np.array([1.00, 0.955, 0.80])
GLOW_RGB = np.array([1.00, 0.82, 0.48])


def sky_color(obs_pct, alt):
    """Color del cielo según oscurecimiento (%) y altura del sol."""
    day = np.array([0.62, 0.76, 0.88])
    low = np.array([0.88, 0.76, 0.62])
    dark = np.array([0.06, 0.08, 0.17])
    base = day if alt > 10 else day * 0.8 + low * 0.2
    f = (obs_pct / 100.0) ** 8        # solo se nota la oscuridad > ~90 %
    return tuple(base * (1 - f) + dark * f)


def crescent_rgba(row, npx=900, field=3.2):
    """Imagen RGBA del sol eclipsado: fotosfera visible + halo.

    field = semitamaño del lienzo en radios solares.
    """
    rs = 1.0
    rm = row['rm'] / row['rs']
    sep = min(row['sep'] / row['rs'], field + rm)   # limita la luna al lienzo
    pa = np.radians(row['pa'])
    mx, my = sep * np.sin(pa), sep * np.cos(pa)

    y, x = np.mgrid[field:-field:npx * 1j, -field:field:npx * 1j]
    d_s = np.hypot(x, y)
    d_m = np.hypot(x - mx, y - my)

    # fotosfera visible (con borde suavizado)
    aa = field * 2 / npx * 1.5
    photo = np.clip((rs - d_s) / aa, 0, 1) * np.clip((d_m - rm) / aa, 0, 1)

    # halo: proporcional a la fracción visible, centrado en el creciente
    frac = max(1.0 - row['obs'] / 100.0, 0.0)
    if frac > 0 and row['obs'] > 0:
        gx, gy = -np.sin(pa) * rs * 0.55, -np.cos(pa) * rs * 0.55
    else:
        gx, gy = 0.0, 0.0
    d_g = np.hypot(x - gx, y - gy)
    glow = np.exp(-np.maximum(d_g - rs, 0) / (0.85 * rs)) * (0.55 * frac ** 0.4)
    glow *= np.clip((d_m - rm) / (0.15 * rs) + 1, 0.25, 1)  # la luna atenúa el halo

    alpha = np.clip(photo + glow, 0, 1)
    rgb = (photo[..., None] * SUN_RGB +
           ((1 - photo) * glow)[..., None] * GLOW_RGB)
    with np.errstate(invalid='ignore', divide='ignore'):
        rgb = np.where(alpha[..., None] > 0, rgb / np.maximum(alpha[..., None], 1e-9), 0)
    out = np.dstack([np.clip(rgb, 0, 1), alpha])
    return out


def draw_crescent(ax, row, cx, cy, r_deg, npx=700, field=3.2, zorder=5):
    img = crescent_rgba(row, npx=npx, field=field)
    e = r_deg * field
    ax.imshow(img, extent=[cx - e, cx + e, cy - e, cy + e], zorder=zorder)
    if row['obs'] > 99.5:
        # el hilo de fotosfera restante es sub-píxel: se dibuja como arco
        # de perlas de Baily en el lado opuesto a la Luna
        th_op = np.radians(row['pa']) + np.pi
        rng_b = np.random.default_rng(3)
        for dth in np.linspace(-1.1, 1.1, 9):
            th = th_op + dth
            bx = cx + r_deg * 0.99 * np.sin(th)
            by = cy + r_deg * 0.99 * np.cos(th)
            s = r_deg * (0.022 + 0.022 * rng_b.uniform()) * (1 - 0.5 * abs(dth))
            ax.add_patch(Circle((bx, by), s, color='#ffffff', zorder=zorder + 2, lw=0))
            ax.add_patch(Circle((bx, by), s * 3, color='#fff3c4', alpha=0.35,
                                zorder=zorder + 1, lw=0))


def halo(ax, cx, cy, r_out, color, strength, npx=400, zorder=3):
    """Halo radial suave (RGBA) sin anillos."""
    y, x = np.mgrid[1:-1:npx * 1j, -1:1:npx * 1j]
    d = np.hypot(x, y)
    a = np.exp(-d * 4.0) * strength
    img = np.dstack([np.broadcast_to(np.array(color), (npx, npx, 3)).copy(), a])
    ax.imshow(img, extent=[cx - r_out, cx + r_out, cy - r_out, cy + r_out],
              zorder=zorder)


# ---------------------------------------------------- 1) secuencia de fases
SEQ = ['19:30', '19:45', '20:00', '20:15', '20:30', '20:33', '20:45', '21:00']
LABEL = {'19:30': 'antes del eclipse', '20:30': 'creciente fino',
         '20:33': 'MÁXIMO', '21:00': 'casi en el horizonte'}

fig, axes = plt.subplots(2, 4, figsize=(16, 8.8))
fig.patch.set_facecolor('#101018')
for ax, h in zip(axes.flat, SEQ):
    row = T33 if h == '20:33' else TAB[h]
    ax.set_facecolor(sky_color(row['obs'], row['alt']))
    draw_crescent(ax, row, 0, 0, 1.0, npx=900, field=3.0)
    ax.set_xlim(-3, 3); ax.set_ylim(-3, 3)
    ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color('#444')
    extra = f"  ·  {LABEL[h]}" if h in LABEL else ''
    tcol = '#ffd27a' if h == '20:33' else 'w'
    ax.set_title(f"{h}{extra}", color=tcol, fontsize=12,
                 fontweight='bold' if h == '20:33' else 'normal')
    ax.text(0, -2.6, f"oscurecimiento {row['obs']:.2f} %  ·  "
            f"alt {row['alt']:.1f}°  ·  az {row['az']:.0f}°",
            color='#dddddd', ha='center', fontsize=9)

fig.suptitle('Eclipse solar · 12-08-2026 · 39.550382, −1.437957 '
             '(mirador del embalse de Contreras, Villargordo del Cabriel)\n'
             'Secuencia de fases · hora local CEST · parcial 19:38 → 21:25 · '
             'máximo 20:33 (magnitud 0,9997 · oscurecimiento 99,99 %)',
             color='w', fontsize=13)
fig.text(0.5, 0.015, 'Orientación: arriba = cénit. La Luna entra por arriba a la derecha '
         'y sale hacia abajo a la izquierda. El brillo del cielo de cada panel sigue el oscurecimiento real.',
         color='#aaaaaa', ha='center', fontsize=9)
plt.tight_layout(rect=[0, 0.03, 1, 0.90])
fig.subplots_adjust(hspace=0.32)
plt.savefig('simulacion_fases.png', dpi=150, facecolor=fig.get_facecolor())
plt.close(fig)
print('simulacion_fases.png')

# ------------------------------------------------- 2) panorama estilo foto
fig, ax = plt.subplots(figsize=(18, 9))
AZ0, AZ1, AL0, AL1 = 268, 298, -2.5, 22

grad = np.zeros((256, 2, 3))
top = np.array([0.45, 0.62, 0.80])
hor = np.array([0.95, 0.80, 0.62])
for i in range(256):
    f = i / 255
    grad[255 - i, :, :] = top * f + hor * (1 - f)
ax.imshow(grad, extent=[AZ0, AZ1, AL0, AL1], aspect='auto', zorder=0)

rng = np.random.default_rng(42)
az_line = np.linspace(AZ0, AZ1, 600)

# sierra lejana (meseta suave como en la foto)
ridge = 0.85 + 0.25 * np.sin((az_line - 270) / 4.5) \
        + 0.08 * np.sin((az_line - 270) * 1.7) + 0.05 * rng.standard_normal(600).cumsum() / 60
ridge = np.clip(ridge, 0.5, 1.4)
ax.fill_between(az_line, AL0, ridge, color='#5a6470', zorder=2, lw=0)

# valle con campos y embalse
mid = -0.4 + 0.5 * np.abs(np.sin((az_line - 265) / 6))
ax.fill_between(az_line, AL0, mid, color='#6d7866', zorder=3, lw=0)
ax.fill_between(az_line, AL0, AL0 + 0.9, color='#79705e', alpha=.6, zorder=3, lw=0)
water = Polygon([(277.5, -0.1), (282.5, 0.05), (283.5, -0.5), (278, -0.8)],
                closed=True, color='#aebfc7', zorder=4, lw=0)
ax.add_patch(water)


def pine(ax, x, base, h, w, color='#2e3a30', z=6):
    n = 6
    for i in range(n):
        f = i / n
        yy = base + h * f
        ww = w * (1 - 0.75 * f)
        ax.add_patch(Polygon([(x - ww, yy), (x + ww, yy), (x, yy + h / n * 2.1)],
                             closed=True, color=color, zorder=z, lw=0))
    ax.plot([x, x], [base - h * 0.15, base + h * 0.2], color='#241d14', lw=2.5, zorder=z - 1)


for x in np.arange(AZ0 + 0.3, AZ1, 0.85):
    hh = 1.3 + rng.uniform(-0.5, 0.9)
    pine(ax, x + rng.uniform(-0.25, 0.25), AL0 + rng.uniform(0, 0.8), hh,
         0.45 + rng.uniform(0, 0.2), color=rng.choice(['#2e3a30', '#36453a', '#27332b']))
pine(ax, 269.3, 2.0, 16, 2.4, color='#222d26', z=8)
pine(ax, 296.8, 4.0, 15, 2.6, color='#222d26', z=8)

# trayectoria del sol
rows = [r for r in D['tabla'] if r['alt'] > -1]
ax.plot([r['az'] for r in rows], [r['alt'] for r in rows],
        color='#f7b733', lw=1.4, ls=(0, (4, 3)), zorder=5, alpha=0.9)

# discos solares (tamaño ×4 para que se aprecie la fase)
R_SUN_DEG = D['tabla'][0]['rs']
SCALE = 4.0
SHOW = ['19:30', '19:50', '20:10', '20:33', '20:50']
for h in SHOW:
    row = T33 if h == '20:33' else TAB[h]
    draw_crescent(ax, row, row['az'], row['alt'], R_SUN_DEG * SCALE,
                  npx=500, field=2.8, zorder=5)
    ax.annotate(h, (row['az'], row['alt']), xytext=(0, 30), textcoords='offset points',
                color='w', ha='center', fontsize=10,
                fontweight='bold' if h == '20:33' else 'normal')

# sol poniéndose semieclipsado a las 21:05 (recortado por el horizonte)
row_set = TAB['21:05']
draw_crescent(ax, row_set, 289.95, 0.45, R_SUN_DEG * SCALE, npx=400, field=1.6, zorder=2)

ax.annotate('MÁXIMO 20:33\noscurecimiento 99,99 %\nmagnitud 0,9997',
            (D['maximo']['az'], D['maximo']['alt']), xytext=(287.0, 12),
            color='w', fontsize=11, ha='left',
            arrowprops=dict(arrowstyle='->', color='w', lw=1.2),
            bbox=dict(boxstyle='round', fc='#000000aa', ec='none'))
ax.annotate('puesta de sol 21:06\n(aún eclipsado ~27 %)',
            (290.0, 0.9), xytext=(291.5, 5.5),
            color='w', fontsize=10,
            arrowprops=dict(arrowstyle='->', color='w', lw=1),
            bbox=dict(boxstyle='round', fc='#000000aa', ec='none'))
ax.text(269.0, 21.3, 'Eclipse solar · 12 agosto 2026 · vista hacia el ONO\n'
        '39.550382, −1.437957 · embalse de Contreras (Villargordo del Cabriel)',
        color='w', fontsize=13, va='top', zorder=10,
        bbox=dict(boxstyle='round', fc='#00000088', ec='none'))
ax.text(269.0, AL0 + 0.35, 'Discos solares dibujados a ×4 de su tamaño real para que se aprecie la fase. '
        'Horas CEST. Parcial: 19:38 → 21:25 (el sol se pone eclipsado a las 21:06).',
        color='#ffffff', fontsize=9, zorder=10,
        bbox=dict(boxstyle='round', fc='#00000066', ec='none'))

for azt, lab in [(270, 'O'), (280, '280°'), (290, '290°')]:
    ax.text(azt, AL0 + 1.15, lab, color='#ffffffcc', ha='center', fontsize=9, zorder=10)
    ax.plot([azt, azt], [AL0 + 0.7, AL0 + 0.95], color='#ffffff88', lw=1, zorder=10)

ax.set_xlim(AZ0, AZ1); ax.set_ylim(AL0, AL1)
ax.set_xlabel('acimut (°)'); ax.set_ylabel('altura sobre el horizonte (°)')
ax.set_xticks([270, 275, 280, 285, 290, 295])
ax.set_aspect('auto')
plt.tight_layout()
plt.savefig('simulacion_panorama.png', dpi=150)
plt.close(fig)
print('simulacion_panorama.png')

# --------------------------------------- 3) vista "realista" del máximo
fig, ax = plt.subplots(figsize=(9, 10.5))
fig.patch.set_facecolor('#0c0e13')
row = T33
grad = np.zeros((300, 2, 3))
top = np.array(sky_color(row['obs'], row['alt'])) * 0.7
band = np.array([0.55, 0.30, 0.18])     # resplandor crepuscular en 360°
for i in range(300):
    f = (i / 299) ** 2.2
    grad[299 - i, :, :] = top * (1 - f) + band * f
ax.imshow(grad, extent=[280, 290, -1.5, 11], aspect='auto', zorder=0)

az_line = np.linspace(280, 290, 300)
ridge = 0.85 + 0.22 * np.sin((az_line - 270) / 4.5) + 0.06 * np.sin((az_line - 270) * 1.9)
ax.fill_between(az_line, -1.5, ridge, color='#0a0c10', zorder=2, lw=0)
rng = np.random.default_rng(7)
for x in np.arange(280.2, 290, 0.5):
    pine(ax, x + rng.uniform(-0.15, 0.15), -1.5 + rng.uniform(0, 0.5),
         1.0 + rng.uniform(0, 0.7), 0.25 + rng.uniform(0, 0.1), color='#05060a', z=6)

# sol en el máximo: hilo de fotosfera + perlas de Baily (×3 tamaño real)
cx, cy = row['az'], row['alt']
rs = R_SUN_DEG * 3.0
rm = rs * 1.0321
pa = np.radians(row['pa'])
sep_px = rs * (row['sep'] / row['rs'])
mx, my = cx + sep_px * np.sin(pa), cy + sep_px * np.cos(pa)
# corona interior / halo suave alrededor del disco oculto
halo(ax, cx, cy, rs * 5.0, [1.0, 0.97, 0.88], 0.85, zorder=3)
ax.add_patch(Circle((cx, cy), rs, color='#fffbe8', zorder=4, lw=0))
ax.add_patch(Circle((mx, my), rm, color='#0c0e13', zorder=5, lw=0))
pa_op = pa + np.pi
rng_b = np.random.default_rng(3)
for dth in np.linspace(-1.0, 1.0, 9):
    th = pa_op + dth
    bx = cx + rs * 0.985 * np.sin(th)
    by = cy + rs * 0.985 * np.cos(th)
    s = rs * (0.03 + 0.03 * rng_b.uniform()) * (1 - 0.45 * abs(dth))
    ax.add_patch(Circle((bx, by), s, color='#ffffff', zorder=6, lw=0))
    ax.add_patch(Circle((bx, by), s * 2.6, color='#fff3c4', alpha=0.45, zorder=6, lw=0))

ax.plot(282.1, 8.3, marker='*', ms=10, color='w', zorder=3)
ax.text(282.1, 8.65, 'Venus', color='#ccccdd', fontsize=9, ha='center')
ax.plot(287.6, 3.4, marker='*', ms=7, color='w', zorder=3)
ax.text(287.6, 3.75, 'Júpiter', color='#ccccdd', fontsize=9, ha='center')

ax.text(280.3, 10.5, 'MÁXIMO · 20:33:11 CEST · 12 agosto 2026', color='w',
        fontsize=14, va='top', zorder=10, fontweight='bold')
ax.text(280.3, 9.9, 'Magnitud 0,9997 · oscurecimiento 99,99 % · sol a 5° de altura.\n'
        'Este punto está EN el límite sur de la franja de totalidad: queda un\n'
        'hilo de fotosfera con perlas de Baily. Oscuridad de crepúsculo profundo,\n'
        'horizonte anaranjado en los 360°, Venus y Júpiter visibles.',
        color='#ddddee', fontsize=10.5, va='top', zorder=10)
ax.text(280.3, -1.3, 'Disco solar a ×3 del tamaño real. Unos 5–10 km al norte la totalidad sería completa (~30–60 s).',
        color='#8899aa', fontsize=9, zorder=10)
ax.set_xlim(280, 290); ax.set_ylim(-1.5, 11)
ax.set_xlabel('acimut (°)', color='w'); ax.set_ylabel('altura (°)', color='w')
ax.tick_params(colors='w')
for s in ax.spines.values():
    s.set_color('#555')
plt.tight_layout()
plt.savefig('simulacion_maximo.png', dpi=150, facecolor=fig.get_facecolor())
plt.close(fig)
print('simulacion_maximo.png')
