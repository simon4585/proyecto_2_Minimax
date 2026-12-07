"""
Opción 3: La guarida del dragón (solo las reglas del juego).

Glosario:
  sala = lugar del mapa (1 a 5). Las salas vecinas están conectadas por un camino.
  ruido = sube cuando el pícaro hace ruido; si llega a 3 el dragón despierta.
  tesoros_recogidos = salas cuyo tesoro el pícaro ya recogió.
  turno = número de turnos ya jugados (0 a 6). Turno par juega el pícaro, impar el guardián.
"""
from collections import namedtuple
from fractions import Fraction as F

NOMBRE = "La guarida del dragón"
PERSONA, PNJ = "Pícaro", "Guardián"

TURNOS_TOTALES = 6
RUIDO_MAXIMO = 3             # con este ruido el dragón despierta
PUNTOS_PARA_GANAR = 3        # puntos de tesoro que necesita el pícaro

# Mapa: qué salas están conectadas con cada sala
SALAS_VECINAS = {1: [2, 3], 2: [1, 4], 3: [1, 4], 4: [2, 3, 5], 5: [4]}
# Puntos de tesoro que hay en cada sala
TESORO_EN_SALA = {1: 0, 2: 2, 3: 1, 4: 1, 5: 1}

Estado = namedtuple("Estado", [
    "turno",
    "sala_picaro",
    "sala_guardian",
    "ruido",
    "tesoros_recogidos",     # tupla con las salas cuyo tesoro ya se recogió
    "picaro_escondido",
    "picaro_capturado",
])


def calcular_distancia(sala_a, sala_b):
    """Mínimo de pasos para ir de una sala a otra."""
    salas_vistas = {sala_a}
    salas_actuales = {sala_a}
    pasos = 0
    while sala_b not in salas_actuales:
        salas_siguientes = set()
        for sala in salas_actuales:
            for vecina in SALAS_VECINAS[sala]:
                if vecina not in salas_vistas:
                    salas_siguientes.add(vecina)
        salas_vistas |= salas_siguientes
        salas_actuales = salas_siguientes
        pasos += 1
    return pasos


# Distancia entre cada par de salas, calculada una sola vez
DISTANCIA = {(a, b): calcular_distancia(a, b) for a in SALAS_VECINAS for b in SALAS_VECINAS}


def puntos_de_tesoro(tesoros_recogidos):
    return sum(TESORO_EN_SALA[sala] for sala in tesoros_recogidos)


def sala_destino(accion):
    """Las acciones de movimiento terminan en el número de sala, por ejemplo 'Caminar a 2'."""
    return int(accion[-1])


def estado_inicial():
    return Estado(turno=0, sala_picaro=1, sala_guardian=3, ruido=0,
                  tesoros_recogidos=(), picaro_escondido=False, picaro_capturado=False)


def juega_la_persona(estado):
    return estado.turno % 2 == 0


def resultado_final(estado):
    """None si la partida sigue. Si terminó: +1 gana el PNJ (guardián), -1 gana la persona (pícaro)."""
    if estado.picaro_capturado or estado.ruido >= RUIDO_MAXIMO:
        return 1
    if estado.turno == TURNOS_TOTALES:
        if puntos_de_tesoro(estado.tesoros_recogidos) >= PUNTOS_PARA_GANAR:
            return -1
        return 1
    return None


def acciones_legales(estado):
    """Acciones que el personaje puede elegir ahora, en el orden de las tablas."""
    if juega_la_persona(estado):
        acciones = [f"Caminar a {sala}" for sala in SALAS_VECINAS[estado.sala_picaro]]
        for sala in SALAS_VECINAS:
            if DISTANCIA[(estado.sala_picaro, sala)] == 2:      # Correr: exactamente 2 pasos
                acciones.append(f"Correr a {sala}")
        acciones.append("Esconderse")
    else:
        acciones = [f"Patrullar a {sala}" for sala in SALAS_VECINAS[estado.sala_guardian]]
        if estado.sala_picaro == estado.sala_guardian:
            acciones.append("Atrapar")
        if estado.sala_picaro in SALAS_VECINAS[estado.sala_guardian]:
            acciones.append("Lanzar red")
        acciones.append("Esperar")
    return acciones


def avanzar_turno(estado, **cambios):
    """Copia el estado, le suma 1 al turno y aplica los cambios indicados."""
    return estado._replace(turno=estado.turno + 1, **cambios)


def picaro_llega_a(estado, sala, ruido_extra):
    """El pícaro llega a una sala: recoge su tesoro (si hay y no estaba recogido) y sube el ruido."""
    tesoros = estado.tesoros_recogidos
    if TESORO_EN_SALA[sala] > 0 and sala not in tesoros:
        tesoros = tuple(sorted(tesoros + (sala,)))
    return avanzar_turno(estado,
                         sala_picaro=sala,
                         ruido=estado.ruido + ruido_extra,
                         tesoros_recogidos=tesoros,
                         picaro_escondido=False)       # al moverse deja de estar escondido


def posibles_resultados(estado, accion):
    """
    Ramas del nodo de azar: lista de (probabilidad, nuevo_estado, texto).
    Las probabilidades son fracciones exactas (no se estiman lanzando dados).
    """
    # ----- Turno del pícaro -----
    if juega_la_persona(estado):
        if accion == "Esconderse":
            return [(F(1), avanzar_turno(estado, picaro_escondido=True), "se esconde")]

        sala = sala_destino(accion)
        if accion.startswith("Caminar"):       # d6: con 1 o 2 el ruido sube 1
            return [(F(2, 6), picaro_llega_a(estado, sala, 1), "d6 = 1 o 2: hace ruido (+1)"),
                    (F(4, 6), picaro_llega_a(estado, sala, 0), "d6 = 3 a 6: sin ruido")]

        # Correr: sin dado, el ruido siempre sube 1
        return [(F(1), picaro_llega_a(estado, sala, 1), "corre: el ruido sube 1")]

    # ----- Turno del guardián -----
    if accion == "Esperar":
        return [(F(1), avanzar_turno(estado), "espera")]

    if accion.startswith("Patrullar"):
        return [(F(1), avanzar_turno(estado, sala_guardian=sala_destino(accion)), "patrulla")]

    # Atrapar y Lanzar red usan un d6 y la probabilidad cambia si el pícaro está escondido
    if accion == "Atrapar":
        probabilidad_exito = F(2, 6) if estado.picaro_escondido else F(4, 6)   # 5+ o 3+
    else:  # Lanzar red
        probabilidad_exito = F(1, 6) if estado.picaro_escondido else F(3, 6)   # solo 6 o 4+

    return [(probabilidad_exito, avanzar_turno(estado, picaro_capturado=True),
             "el dado acierta: pícaro capturado"),
            (1 - probabilidad_exito, avanzar_turno(estado), "el dado falla")]


def ventaja_inmediata(estado):
    """Solo la usa el jugador voraz: poco tesoro, mucho ruido y cercanía al pícaro favorecen al guardián."""
    cercania = DISTANCIA[(estado.sala_picaro, estado.sala_guardian)]
    return -2 * puntos_de_tesoro(estado.tesoros_recogidos) + estado.ruido - cercania


def describir_estado(estado):
    texto = f"Turno {min(estado.turno + 1, TURNOS_TOTALES)}/{TURNOS_TOTALES}"
    texto += f" | {PERSONA}: sala {estado.sala_picaro}"
    if estado.picaro_escondido:
        texto += " (escondido)"
    texto += f" | {PNJ}: sala {estado.sala_guardian}"
    texto += f" | Ruido: {estado.ruido}/{RUIDO_MAXIMO}"
    texto += f" | Tesoro: {puntos_de_tesoro(estado.tesoros_recogidos)} puntos (necesita {PUNTOS_PARA_GANAR})"
    return texto
