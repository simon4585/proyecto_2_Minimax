"""
Opción 1: La cripta del nigromante (solo las reglas del juego).

Glosario:
  vida = puntos de vida (PV). Si llegan a 0, el personaje pierde.
  escudo = True si el personaje tiene un escudo activo (reduce 3 el próximo daño).
  turno = número de turnos ya jugados (0 a 6). Turno par juega el paladín, impar el nigromante.
"""
from collections import namedtuple
from fractions import Fraction as F

NOMBRE = "La cripta del nigromante"
PERSONA, PNJ = "Paladín", "Nigromante"

VIDA_INICIAL_PALADIN = 12
VIDA_INICIAL_NIGROMANTE = 11
TURNOS_TOTALES = 6

# El estado del juego es una tupla con nombre (no se puede modificar, solo copiar con cambios)
Estado = namedtuple("Estado", [
    "turno",
    "vida_paladin",
    "vida_nigromante",
    "escudo_paladin",
    "escudo_nigromante",
    "pocion_disponible",    # el paladín la puede usar una sola vez
    "drenar_disponible",    # el nigromante lo puede usar una sola vez
])


def estado_inicial():
    return Estado(turno=0,
                  vida_paladin=VIDA_INICIAL_PALADIN,
                  vida_nigromante=VIDA_INICIAL_NIGROMANTE,
                  escudo_paladin=False,
                  escudo_nigromante=False,
                  pocion_disponible=True,
                  drenar_disponible=True)


def juega_la_persona(estado):
    return estado.turno % 2 == 0


def avanzar_turno(estado, **cambios):
    """Copia el estado, le suma 1 al turno y aplica los cambios indicados."""
    return estado._replace(turno=estado.turno + 1, **cambios)


def resultado_final(estado):
    """None si la partida sigue. Si terminó: +1 gana el PNJ, -1 gana la persona, 0 empate."""
    if estado.vida_paladin <= 0:
        return 1
    if estado.vida_nigromante <= 0:
        return -1
    if estado.turno == TURNOS_TOTALES:
        if estado.vida_nigromante > estado.vida_paladin:
            return 1
        if estado.vida_nigromante < estado.vida_paladin:
            return -1
        return 0
    return None


def acciones_legales(estado):
    """Acciones que el personaje puede elegir ahora, en el orden de las tablas."""
    if juega_la_persona(estado):
        acciones = ["Espada", "Golpe sagrado"]
        if not estado.escudo_paladin:
            acciones.append("Escudo")
        if estado.pocion_disponible:
            acciones.append("Poción")
    else:
        acciones = ["Rayo", "Maldición"]
        if not estado.escudo_nigromante:
            acciones.append("Escudo")
        if estado.drenar_disponible:
            acciones.append("Drenar vida")
    return acciones


def recibir_dano(vida, escudo, dano):
    """
    Aplica un daño. Si hay daño y hay escudo, el daño baja 3 (mínimo 0) y el escudo se gasta.
    Devuelve (vida_nueva, escudo_nuevo, dano_real_recibido).
    """
    if dano == 0:
        return vida, escudo, 0
    if escudo:
        dano = max(0, dano - 3)
        escudo = False
    return vida - dano, escudo, dano


def atacar(estado, dano, drenando=False):
    """Ataca quien tiene el turno. Si drenando=True, el nigromante se cura lo que dañó."""
    if juega_la_persona(estado):
        vida, escudo, _ = recibir_dano(estado.vida_nigromante, estado.escudo_nigromante, dano)
        return avanzar_turno(estado, vida_nigromante=vida, escudo_nigromante=escudo)

    vida, escudo, dano_real = recibir_dano(estado.vida_paladin, estado.escudo_paladin, dano)
    nuevo_estado = avanzar_turno(estado, vida_paladin=vida, escudo_paladin=escudo)
    if drenando:
        vida_con_curacion = min(VIDA_INICIAL_NIGROMANTE, estado.vida_nigromante + dano_real)
        nuevo_estado = nuevo_estado._replace(vida_nigromante=vida_con_curacion,
                                             drenar_disponible=False)
    return nuevo_estado


def posibles_resultados(estado, accion):
    """
    Ramas del nodo de azar: lista de (probabilidad, nuevo_estado, texto).
    Las probabilidades son fracciones exactas (no se estiman lanzando dados).
    """
    if accion in ("Espada", "Rayo"):                      # daño d4, siempre acierta
        return [(F(1, 4), atacar(estado, dado), f"d4 = {dado}: {dado} de daño")
                for dado in range(1, 5)]

    if accion in ("Golpe sagrado", "Maldición"):          # d6: con 4 o más hace 6 de daño
        return [(F(1, 2), atacar(estado, 6), "d6 = 4, 5 o 6: 6 de daño"),
                (F(1, 2), atacar(estado, 0), "d6 = 1, 2 o 3: falla")]

    if accion == "Escudo":                                # sin dado
        if juega_la_persona(estado):
            nuevo_estado = avanzar_turno(estado, escudo_paladin=True)
        else:
            nuevo_estado = avanzar_turno(estado, escudo_nigromante=True)
        return [(F(1), nuevo_estado, "escudo activado")]

    if accion == "Poción":                                # cura d4 + 2, una sola vez
        resultados = []
        for dado in range(1, 5):
            vida = min(VIDA_INICIAL_PALADIN, estado.vida_paladin + dado + 2)
            nuevo_estado = avanzar_turno(estado, vida_paladin=vida, pocion_disponible=False)
            resultados.append((F(1, 4), nuevo_estado, f"d4 = {dado}: cura {dado + 2} de vida"))
        return resultados

    if accion == "Drenar vida":                           # daño d4 y se cura lo mismo
        return [(F(1, 4), atacar(estado, dado, drenando=True), f"d4 = {dado}: drena vida")
                for dado in range(1, 5)]


def ventaja_inmediata(estado):
    """Solo la usa el jugador voraz: cuánta más vida tiene el PNJ que la persona."""
    return estado.vida_nigromante - estado.vida_paladin


def describir_estado(estado):
    texto = f"Turno {min(estado.turno + 1, TURNOS_TOTALES)}/{TURNOS_TOTALES}"
    texto += f" | {PERSONA}: {estado.vida_paladin} de vida"
    if estado.escudo_paladin:
        texto += " (con escudo)"
    texto += f" | {PNJ}: {estado.vida_nigromante} de vida"
    if estado.escudo_nigromante:
        texto += " (con escudo)"
    return texto
