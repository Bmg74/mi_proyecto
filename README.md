# Simulación · Eclipse solar del 12 de agosto de 2026

**Observador:** 39.550382 N, −1.437957 O · mirador sobre el embalse de Contreras,
Villargordo del Cabriel (València) · altitud estimada 850 m.

Cálculo astronómico propio con [Skyfield](https://rhodesmill.org/skyfield/) y la
efeméride JPL DE421 (`calcular_eclipse.py`). Imágenes generadas con
`simular_eclipse.py`. Horas en **hora local CEST (UTC+2)**.

## Resultado principal

Desde este punto el eclipse será **parcial pero extremadamente profundo**:

| Evento | Hora (CEST) | Altura del Sol | Acimut |
|---|---|---|---|
| Inicio del eclipse (C1) | **19:38:20** | 15,5° | 276,6° (ONO) |
| **Máximo** | **20:33:11** | 5,2° | 285,0° (ONO) |
| Puesta de sol (geométrica) | 21:05:41 | 0° | 290,1° |
| Fin del eclipse (C4, bajo el horizonte) | 21:24:39 | −4,2° | 293,1° |

- **Magnitud en el máximo: 0,9997 · oscurecimiento: 99,99 %**
- El sol se pone **todavía eclipsado** (~27 % oculto). Con el horizonte real de
  cerros (PeakFinder da 21:01) desaparecerá unos minutos antes de la puesta geométrica.

### Estás exactamente en el límite sur de la totalidad

La separación mínima Luna–Sol calculada (0,517′) prácticamente coincide con la
diferencia de radios aparentes (0,508′): el punto queda **sobre la línea del
límite sur** de la franja de totalidad, con un margen de menos de 1″ de arco
(menos que la incertidumbre del perfil del limbo lunar). En la práctica:

- En este punto verás un **hilo finísimo de fotosfera / perlas de Baily**
  durante unos segundos en torno a las 20:33, con oscuridad de crepúsculo
  profundo, horizonte anaranjado en los 360° y Venus y Júpiter visibles.
- **Desplazándote solo 5–10 km hacia el norte** (p. ej. hacia la N-III /
  Minglanilla) la totalidad sería completa, con ~30–60 s de sol negro y corona.
  Merece mucho la pena ese desplazamiento.

### Geometría de la fase (para interpretar las imágenes)

La Luna entra por la **parte superior derecha** del disco solar y sale por la
**inferior izquierda** (orientación con el cénit hacia arriba). Todo ocurre con
el sol muy bajo, descendiendo de 15° a 0° sobre el ONO — exactamente la vista
de la foto del mirador (sol a ~17° de altura, az ~276° el 1-mayo a las 19:41,
casi la misma dirección).

## Imágenes

| Archivo | Contenido |
|---|---|
| `simulacion_fases.png` | Secuencia de 8 instantes: forma de la fase, brillo del cielo, altura y acimut |
| `simulacion_panorama.png` | Vista hacia el ONO (estilo de la foto del mirador) con la trayectoria del sol eclipsado hasta su puesta |
| `simulacion_maximo.png` | Recreación del instante del máximo (20:33:11): perlas de Baily, cielo oscuro, Venus y Júpiter |

## Nota sobre la tabla aportada

La fila «Villargordo del Cabriel · inicio 09:46:09 · máximo 10:53:24 ·
fin 12:06:27 · magnitud 0,91» **no corresponde al eclipse del 12-08-2026**,
sino al **eclipse del 2 de agosto de 2027** (que en esta zona es parcial,
por la mañana). El del 12-08-2026 ocurre al atardecer, como muestran las
capturas de PeakFinder (parcial 19:38 → puesta ~21:01), y aquí su magnitud
es 0,9997, no 0,91.

## Seguridad

Gafas de eclipse homologadas (ISO 12312-2) durante TODA la fase parcial.
Incluso con un 99,99 % de oscurecimiento, el hilo de fotosfera restante daña
la retina. Solo en totalidad completa (unos km al norte) puede mirarse sin
protección durante los segundos de sol negro.

## Reproducir

```bash
pip install skyfield skyfield-data numpy matplotlib
python3 calcular_eclipse.py   # genera eclipse_datos.json
python3 simular_eclipse.py    # genera los 3 PNG
```
