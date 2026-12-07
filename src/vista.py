"""Presentación: cómo se muestra el estado de cada juego en consola."""
from src.juegos import cripta, guarida


def _describir_cripta(estado):
    texto = f"Turno {min(estado.turno + 1, cripta.TURNOS_TOTALES)}/{cripta.TURNOS_TOTALES}"
    texto += f" | {cripta.PERSONA}: {estado.vida_paladin} de vida"
    if estado.escudo_paladin:
        texto += " (con escudo)"
    texto += f" | {cripta.PNJ}: {estado.vida_nigromante} de vida"
    if estado.escudo_nigromante:
        texto += " (con escudo)"
    return texto


def _describir_guarida(estado):
    texto = f"Turno {min(estado.turno + 1, guarida.TURNOS_TOTALES)}/{guarida.TURNOS_TOTALES}"
    texto += f" | {guarida.PERSONA}: sala {estado.sala_picaro}"
    if estado.picaro_escondido:
        texto += " (escondido)"
    texto += f" | {guarida.PNJ}: sala {estado.sala_guardian}"
    texto += f" | Ruido: {estado.ruido}/{guarida.RUIDO_MAXIMO}"
    puntos = guarida.puntos_de_tesoro(estado.tesoros_recogidos)
    texto += f" | Tesoro: {puntos} puntos (necesita {guarida.PUNTOS_PARA_GANAR})"
    return texto


_DESCRIPTORES = {cripta: _describir_cripta, guarida: _describir_guarida}


def describir_estado(juego, estado):
    return _DESCRIPTORES[juego](estado)