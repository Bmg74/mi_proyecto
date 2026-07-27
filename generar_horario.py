#!/usr/bin/env python3
"""Genera el horario de observación del eclipse solar del 12 de agosto de 2026.

Lee eclipse_datos.json y produce un programa detallado del día (horas CEST,
UTC+2) con avisos de preparación, hitos de oscurecimiento, notas de seguridad
y un resumen de eventos astronómicos secundarios.

Salida:
  horario_observacion.txt  — texto plano listo para imprimir o consultar
  horario_observacion.json — misma información en JSON para otras herramientas
"""
import json
from datetime import datetime, timedelta
from pathlib import Path

DATOS = Path(__file__).parent / 'eclipse_datos.json'
HORARIO_TXT = Path(__file__).parent / 'horario_observacion.txt'
HORARIO_JSON = Path(__file__).parent / 'horario_observacion.json'

FECHA = '2026-08-12'
FMT_HM = '%H:%M'


def hhmm(hora_str):
    """Trunca HH:MM:SS a HH:MM."""
    return hora_str[:5]


def sumar_min(hora_str, minutos):
    """Devuelve HH:MM resultado de sumar 'minutos' a una hora HH:MM[:SS]."""
    t = datetime.strptime(hora_str[:5], FMT_HM)
    return (t + timedelta(minutes=minutos)).strftime(FMT_HM)


def hito_oscurecimiento(tabla, pct_objetivo, antes_de_hora):
    """Devuelve la fila de la tabla (fase ascendente) más próxima al oscurecimiento pedido."""
    ascendente = [r for r in tabla if r['hora'][:5] <= antes_de_hora]
    return min(ascendente, key=lambda r: abs(r['obs'] - pct_objetivo))


def construir_eventos(datos):
    c1 = datos['C1 (inicio parcial)']
    maximo = datos['maximo']
    puesta = datos['puesta_sol']
    c4 = datos['C4 (fin parcial)']
    tabla = datos['tabla']

    eventos = []

    # --- Preparación ---
    eventos.append({
        'hora': '17:00',
        'tipo': 'preparacion',
        'titulo': 'Salida hacia el mirador',
        'notas': (
            'Trayecto hasta el mirador sobre el embalse de Contreras '
            '(Villargordo del Cabriel, Valencia). Prever tráfico y '
            'aparcar con antelación. Llevar agua, comida y ropa de abrigo.'
        ),
    })
    eventos.append({
        'hora': '18:00',
        'tipo': 'preparacion',
        'titulo': 'Llegada y montaje de equipos',
        'notas': (
            'Instalar trípode y cámara orientados hacia az. 276-285 deg (ONO). '
            'Montar filtro solar certificado. Comprobar gafas de eclipse '
            '(ISO 12312-2). Cargar baterias y verificar tarjeta SD.'
        ),
    })
    eventos.append({
        'hora': '19:00',
        'tipo': 'preparacion',
        'titulo': 'Comprobacion final de equipos',
        'notas': (
            'El sol esta a ~22 deg de altura, az ~270 deg. '
            'Enfocar y encuadrar el disco solar con el filtro puesto. '
            'Confirmar ajustes de exposicion para fotosfera brillante y para '
            'el maximo (muy tenue). Revisar configuracion de video si procede.'
        ),
    })

    # --- Aviso C1 ---
    eventos.append({
        'hora': sumar_min(c1['hora'], -15),
        'tipo': 'aviso',
        'titulo': 'AVISO: el eclipse comienza en 15 minutos',
        'notas': (
            f'Sol a {c1["alt"]:.0f} deg de altura, az {c1["az"]:.0f} deg. '
            'Ponerse las gafas de eclipse. Iniciar grabacion de video si se desea.'
        ),
    })
    eventos.append({
        'hora': sumar_min(c1['hora'], -5),
        'tipo': 'aviso',
        'titulo': 'AVISO: el eclipse comienza en 5 minutos',
        'notas': 'Ultimo momento para ajustar encuadre. Manos libres y gafas puestas.',
    })

    # --- C1 ---
    eventos.append({
        'hora': hhmm(c1['hora']),
        'tipo': 'contacto',
        'titulo': f'C1 - Inicio del eclipse parcial  [{c1["hora"]}]',
        'notas': (
            'La Luna hace su primer contacto exterior con el Sol. '
            f'Alt. sol: {c1["alt"]:.1f} deg  |  Az: {c1["az"]:.1f} deg (ONO). '
            'Usar SIEMPRE gafas de eclipse a partir de este momento. '
            'La mota oscura en el limbo solar ira creciendo.'
        ),
    })

    # --- Hitos de oscurecimiento (solo fase ascendente, antes del maximo) ---
    hora_max_hm = hhmm(maximo['hora'])
    for pct in (25, 50, 75, 90):
        fila = hito_oscurecimiento(tabla, pct, hora_max_hm)
        eventos.append({
            'hora': hhmm(fila['hora']),
            'tipo': 'progreso',
            'titulo': f'~{pct}% del disco solar cubierto',
            'notas': (
                f'Oscurecimiento calculado: {fila["obs"]:.0f}%  |  '
                f'Alt. sol: {fila["alt"]:.1f} deg  |  '
                f'El cielo empieza a adquirir un tono inusual.'
            ),
        })

    # --- Avisos maximo ---
    eventos.append({
        'hora': sumar_min(maximo['hora'], -10),
        'tipo': 'aviso',
        'titulo': 'AVISO: el maximo se acerca (10 min)',
        'notas': (
            'El cielo oscurece de forma notable. '
            'Venus (az ~270 deg) y Jupiter (az ~295 deg) pueden volverse visibles. '
            'Temperatura ambiente descendra varios grados.'
        ),
    })
    eventos.append({
        'hora': sumar_min(maximo['hora'], -3),
        'tipo': 'aviso',
        'titulo': 'AVISO CRITICO: maximo en 3 minutos',
        'notas': (
            'Oscuridad de crepusculo profundo. Horizonte 360 deg anaranjado. '
            'NO retirar las gafas aunque parezca noche: el hilo de fotosfera '
            'restante es invisible a simple vista pero danina para la retina.'
        ),
    })

    # --- MAXIMO ---
    eventos.append({
        'hora': hhmm(maximo['hora']),
        'tipo': 'maximo',
        'titulo': f'MAXIMO del eclipse  [{maximo["hora"]}]',
        'notas': (
            f'Magnitud: {maximo["magnitud"]:.4f}  |  '
            f'Oscurecimiento: {maximo["oscurecimiento"]:.2f}%\n'
            f'Alt. sol: {maximo["alt"]:.1f} deg  |  Az: {maximo["az"]:.1f} deg (ONO)\n'
            'Perlas de Baily / hilo de fotosfera durante ~3-5 segundos.\n'
            'Venus (~az 270 deg) y Jupiter (~az 295 deg) visibles a simple vista.\n'
            'SEGUIR CON LAS GAFAS EN TODO MOMENTO. Solo a 5-10 km al norte '
            'habria totalidad completa (sol negro y corona visible).'
        ),
    })

    # --- Post-maximo ---
    eventos.append({
        'hora': sumar_min(maximo['hora'], +10),
        'tipo': 'progreso',
        'titulo': 'El eclipse retrocede; la Luna se aleja',
        'notas': (
            'El oscurecimiento disminuye gradualmente. El cielo recupera luminosidad. '
            'Mantener las gafas puestas mientras el sol sea visible.'
        ),
    })

    # --- Puesta de sol ---
    eventos.append({
        'hora': sumar_min(puesta['hora'], -5),
        'tipo': 'aviso',
        'titulo': 'AVISO: puesta de sol en 5 minutos (eclipse activo)',
        'notas': (
            f'Az. de puesta: {puesta["az"]:.0f} deg. '
            f'El sol se pondra todavia con {puesta["oscurecimiento"]:.0f}% del disco cubierto. '
            'Buscar linea de horizonte despejada hacia el ONO. '
            'Con el horizonte real de cerros la desaparicion puede ser ~21:01.'
        ),
    })
    eventos.append({
        'hora': hhmm(puesta['hora']),
        'tipo': 'puesta_sol',
        'titulo': f'Puesta de sol geometrica  [{puesta["hora"]}]',
        'notas': (
            f'El sol desaparece bajo el horizonte con {puesta["oscurecimiento"]:.0f}% '
            f'del disco todavia cubierto. Az: {puesta["az"]:.0f} deg.\n'
            'A partir de aqui se pueden quitar las gafas de eclipse: '
            'el sol ya no es visible. La fase parcial continua bajo el horizonte.'
        ),
    })

    # --- Fin oficial (bajo el horizonte) ---
    eventos.append({
        'hora': hhmm(c4['hora']),
        'tipo': 'fin',
        'titulo': f'C4 - Fin oficial del eclipse  [{c4["hora"]}]',
        'notas': (
            f'La Luna completa el ultimo contacto exterior con el Sol '
            f'(alt. sol {c4["alt"]:.1f} deg, az {c4["az"]:.1f} deg — bajo el horizonte). '
            'El eclipse ha terminado oficialmente.'
        ),
    })

    # --- Recogida ---
    eventos.append({
        'hora': sumar_min(puesta['hora'], +20),
        'tipo': 'preparacion',
        'titulo': 'Recogida de equipos',
        'notas': (
            'Con la luz del crepusculo recoger trípode y accesorios. '
            'Revisar capturas antes de marcharse. '
            'Recordar desmontar el filtro solar de la camara.'
        ),
    })

    eventos.sort(key=lambda e: e['hora'])
    return eventos


ETIQUETAS = {
    'preparacion': '[PREP]',
    'aviso':       '[!]   ',
    'contacto':    '[C1]  ',
    'progreso':    '[-->] ',
    'maximo':      '[MAX] ',
    'puesta_sol':  '[SOL] ',
    'fin':         '[C4]  ',
}

SEP_MAYOR = '=' * 72
SEP_MENOR = '-' * 72


def formatear_txt(eventos):
    lineas = [
        SEP_MAYOR,
        '  HORARIO DE OBSERVACION  -  ECLIPSE SOLAR 12-08-2026',
        '  Mirador embalse de Contreras · Villargordo del Cabriel (Valencia)',
        '  Horas en CEST (UTC+2)',
        SEP_MAYOR,
        '',
    ]
    tipo_anterior = None
    for ev in eventos:
        # separador visual entre bloques de distinto tipo
        if tipo_anterior and tipo_anterior != ev['tipo'] and ev['tipo'] in ('contacto', 'maximo', 'puesta_sol', 'fin'):
            lineas.append(SEP_MENOR)
        etq = ETIQUETAS.get(ev['tipo'], '      ')
        lineas.append(f"  {ev['hora']}  {etq}  {ev['titulo']}")
        for parte in ev['notas'].split('\n'):
            lineas.append(f"            {parte.strip()}")
        lineas.append('')
        tipo_anterior = ev['tipo']

    lineas += [
        SEP_MENOR,
        '  SEGURIDAD: usar gafas ISO 12312-2 durante TODA la fase parcial.',
        '  Con 99,99% de oscurecimiento el hilo de fotosfera restante',
        '  puede causar dano ocular permanente en segundos.',
        SEP_MAYOR,
    ]
    return '\n'.join(lineas)


def main():
    with open(DATOS, encoding='utf-8') as f:
        datos = json.load(f)

    eventos = construir_eventos(datos)

    txt = formatear_txt(eventos)
    print(txt)

    HORARIO_TXT.write_text(txt + '\n', encoding='utf-8')
    print(f'\nGuardado: {HORARIO_TXT}')

    payload = {'fecha': FECHA, 'zona_horaria': 'CEST (UTC+2)', 'eventos': eventos}
    HORARIO_JSON.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + '\n',
        encoding='utf-8',
    )
    print(f'Guardado: {HORARIO_JSON}')


if __name__ == '__main__':
    main()
