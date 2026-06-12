#!/usr/bin/env python3
"""Circunstancias locales del eclipse solar del 12 de agosto de 2026.

Observador: 39.550382 N, -1.437957 W (mirador sobre el embalse de Contreras,
Villargordo del Cabriel, Valencia). Altitud estimada: 850 m.
"""
import json
import numpy as np
from skyfield.api import load, wgs84
from skyfield_data import get_skyfield_data_path
import os

LAT, LON, ELEV = 39.550382, -1.437957, 850.0
K_MOON = 0.272281          # radio lunar medio en radios terrestres (IAU, eclipses)
R_EARTH_KM = 6378.1366
R_SUN_KM = 696000.0

ts = load.timescale()
eph = load(os.path.join(get_skyfield_data_path(), 'de421.bsp'))
earth, sun, moon = eph['earth'], eph['sun'], eph['moon']
obs = earth + wgs84.latlon(LAT, LON, elevation_m=ELEV)


def circumstances(t):
    """Devuelve dict con geometría sol/luna en el instante t (topocéntrico aparente)."""
    s = obs.at(t).observe(sun).apparent()
    m = obs.at(t).observe(moon).apparent()
    alt_s, az_s, d_s = s.altaz()
    alt_m, az_m, d_m = m.altaz()
    sep = s.separation_from(m).degrees
    rs = np.degrees(np.arcsin(R_SUN_KM / d_s.km))            # radio aparente del sol
    rm = np.degrees(np.arcsin(K_MOON * R_EARTH_KM / d_m.km)) # radio aparente de la luna
    # magnitud del eclipse
    mag = (rs + rm - sep) / (2.0 * rs)
    return dict(alt_s=alt_s.degrees, az_s=az_s.degrees,
                alt_m=alt_m.degrees, az_m=az_m.degrees,
                sep=sep, rs=rs, rm=rm, mag=mag)


def obscuration(sep, rs, rm):
    """Fracción del disco solar oculta por la luna."""
    if sep >= rs + rm:
        return 0.0
    if sep <= abs(rm - rs):
        return 1.0 if rm >= rs else (rm / rs) ** 2
    # área de la lente de intersección de dos círculos
    d, r1, r2 = sep, rs, rm
    a1 = r1**2 * np.arccos((d**2 + r1**2 - r2**2) / (2 * d * r1))
    a2 = r2**2 * np.arccos((d**2 + r2**2 - r1**2) / (2 * d * r2))
    a3 = 0.5 * np.sqrt((-d + r1 + r2) * (d + r1 - r2) * (d - r1 + r2) * (d + r1 + r2))
    return float((a1 + a2 - a3) / (np.pi * r1**2))


def refine(f, t0, t1, iters=60):
    """Bisección sobre f (cambia de signo entre t0 y t1). Devuelve tiempo."""
    ts_ = ts
    for _ in range(iters):
        tm = ts_.tt_jd((t0.tt + t1.tt) / 2)
        if f(t0) * f(tm) <= 0:
            t1 = tm
        else:
            t0 = tm
    return ts_.tt_jd((t0.tt + t1.tt) / 2)


# malla de búsqueda: 12-ago-2026, 16:00–21:00 UTC
grid = [ts.utc(2026, 8, 12, 16, m) for m in range(0, 300)]
vals = [circumstances(t) for t in grid]

f_contact = lambda t: (lambda c: c['sep'] - (c['rs'] + c['rm']))(circumstances(t))
f_total = lambda t: (lambda c: c['sep'] - abs(c['rm'] - c['rs']))(circumstances(t))
f_alt = lambda t: circumstances(t)['alt_s']

# C1 y C4
signs = [f_contact(t) for t in grid]
contacts = []
for i in range(len(grid) - 1):
    if signs[i] * signs[i + 1] <= 0:
        contacts.append(refine(f_contact, grid[i], grid[i + 1]))

# totalidad?
tsigns = [f_total(t) for t in grid]
totals = []
for i in range(len(grid) - 1):
    if tsigns[i] * tsigns[i + 1] <= 0:
        totals.append(refine(f_total, grid[i], grid[i + 1]))

# máximo: minimizar separación (sección áurea)
def golden_min(f, t0, t1, iters=80):
    g = (np.sqrt(5) - 1) / 2
    a, b = t0.tt, t1.tt
    c, d = b - g * (b - a), a + g * (b - a)
    while abs(b - a) > 1e-9 and iters > 0:
        if f(ts.tt_jd(c)) < f(ts.tt_jd(d)):
            b = d
        else:
            a = c
        c, d = b - g * (b - a), a + g * (b - a)
        iters -= 1
    return ts.tt_jd((a + b) / 2)

i_min = int(np.argmin([v['sep'] for v in vals]))
t_max = golden_min(lambda t: circumstances(t)['sep'],
                   grid[max(0, i_min - 2)], grid[min(len(grid) - 1, i_min + 2)])

# puesta de sol (alt centro = -0.833° aprox con refracción + semidiámetro)
f_set = lambda t: circumstances(t)['alt_s'] + 0.833
asigns = [f_set(t) for t in grid]
t_set = None
for i in range(len(grid) - 1):
    if asigns[i] > 0 and asigns[i + 1] <= 0:
        t_set = refine(f_set, grid[i], grid[i + 1])
        break


def fmt(t):
    """UTC -> hora local CEST (UTC+2)."""
    from datetime import timedelta
    dt = t.utc_datetime() + timedelta(hours=2)
    return dt.strftime('%H:%M:%S')


out = {}
print(f"== Eclipse 12-08-2026 en {LAT}, {LON} (alt. {ELEV:.0f} m) ==")
print("Horas en CEST (UTC+2)\n")
names = ['C1 (inicio parcial)', 'C4 (fin parcial)']
for name, t in zip(names, contacts):
    c = circumstances(t)
    print(f"{name}: {fmt(t)}  alt sol {c['alt_s']:.1f}°  az {c['az_s']:.1f}°")
    out[name] = dict(hora=fmt(t), alt=round(c['alt_s'], 2), az=round(c['az_s'], 2))

if totals:
    for name, t in zip(['C2 (inicio totalidad)', 'C3 (fin totalidad)'], totals):
        c = circumstances(t)
        print(f"{name}: {fmt(t)}  alt {c['alt_s']:.1f}°  az {c['az_s']:.1f}°")
        out[name] = dict(hora=fmt(t), alt=round(c['alt_s'], 2), az=round(c['az_s'], 2))
    dur = (totals[1].tt - totals[0].tt) * 86400
    print(f"Duración totalidad: {dur:.1f} s")
    out['duracion_totalidad_s'] = round(dur, 1)
else:
    print("SIN totalidad en este punto (eclipse parcial)")

c = circumstances(t_max)
ob = obscuration(c['sep'], c['rs'], c['rm'])
print(f"\nMÁXIMO: {fmt(t_max)}  magnitud {c['mag']:.4f}  oscurecimiento {ob*100:.2f}%")
print(f"  alt sol {c['alt_s']:.2f}°  az {c['az_s']:.2f}°  sep {c['sep']*60:.3f}'  "
      f"rs {c['rs']*60:.3f}'  rm {c['rm']*60:.3f}'  ratio rm/rs {c['rm']/c['rs']:.4f}")
out['maximo'] = dict(hora=fmt(t_max), magnitud=round(float(c['mag']), 4),
                     oscurecimiento=round(ob * 100, 2),
                     alt=round(c['alt_s'], 2), az=round(c['az_s'], 2))

if t_set is not None:
    cs = circumstances(t_set)
    obs_set = obscuration(cs['sep'], cs['rs'], cs['rm'])
    print(f"\nPuesta de sol: {fmt(t_set)}  az {cs['az_s']:.1f}°  "
          f"oscurecimiento aún {obs_set*100:.1f}%")
    out['puesta_sol'] = dict(hora=fmt(t_set), az=round(cs['az_s'], 2),
                             oscurecimiento=round(obs_set * 100, 1))

# tabla cada 10 min para la simulación gráfica + ángulo de posición de la luna
print("\nhora_local  alt_sol  az_sol  magnitud  oscur%  PA_luna(desde vertical)")
tabla = []
for m in range(0, 200, 5):
    t = ts.utc(2026, 8, 12, 17, 20 + m)
    c = circumstances(t)
    if c['alt_s'] < -1:
        break
    ob = obscuration(c['sep'], c['rs'], c['rm'])
    dx = (c['az_m'] - c['az_s']) * np.cos(np.radians(c['alt_s']))
    dy = c['alt_m'] - c['alt_s']
    pa = np.degrees(np.arctan2(dx, dy))  # 0 = luna encima del sol, + hacia la dcha
    print(f"{fmt(t)}  {c['alt_s']:7.2f} {c['az_s']:7.2f}  {max(0,c['mag']):.3f}  "
          f"{ob*100:6.2f}  {pa:7.1f}")
    tabla.append(dict(hora=fmt(t), alt=c['alt_s'], az=c['az_s'],
                      mag=float(max(0, c['mag'])), obs=ob * 100, pa=float(pa),
                      sep=c['sep'], rs=c['rs'], rm=c['rm']))

out['tabla'] = tabla
with open('/home/user/mi_proyecto/eclipse_datos.json', 'w') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("\nguardado eclipse_datos.json")
