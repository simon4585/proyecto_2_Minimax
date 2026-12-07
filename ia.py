"""
IA del PNJ: minimax con nodos de azar (expectiminimax).
Este archivo NO conoce las reglas de ningún juego. Solo le pide al juego:
  - juego.resultado_final(estado)             -> +1, 0, -1 o None si la partida sigue
  - juego.juega_la_persona(estado)            -> True si le toca a la persona, False si le toca al PNJ
  - juego.acciones_legales(estado)            -> lista de acciones posibles
  - juego.posibles_resultados(estado, accion) -> lista de (probabilidad, nuevo_estado, texto)

Valor de un estado (siempre desde el punto de vista del PNJ):
  +1 = gana el PNJ     0 = empate     -1 = gana la persona

Tres tipos de nodo:
  MAX  (juega el PNJ)      -> el mayor valor de sus acciones
  MIN  (juega la persona)  -> el menor valor de sus acciones
  AZAR (decide el dado)    -> suma de probabilidad * valor de cada resultado
"""
from fractions import Fraction


class Minimax:
    def __init__(self, juego, usar_memoria=False):
        self.juego = juego
        self.nodos_recorridos = 0     # cuenta nodos de estado y nodos de azar
        # La memoria NO cambia el resultado: solo evita recalcular estados repetidos.
        # En el juego va apagada (se recorre el árbol completo); en los experimentos se prende para ir más rápido.
        self.usar_memoria = usar_memoria
        self.valores_guardados = {}

    def valor_del_estado(self, estado):
        """Nodo MAX, MIN u hoja. Recorre el árbol hasta el final de la partida."""
        if self.usar_memoria and estado in self.valores_guardados:
            return self.valores_guardados[estado]

        self.nodos_recorridos += 1
        resultado = self.juego.resultado_final(estado)

        if resultado is not None:
            valor = Fraction(resultado)                # hoja: la partida terminó
        else:
            valores = [self.valor_de_la_accion(estado, accion)
                       for accion in self.juego.acciones_legales(estado)]
            if self.juego.juega_la_persona(estado):
                valor = min(valores)                   # nodo MIN
            else:
                valor = max(valores)                   # nodo MAX

        if self.usar_memoria:
            self.valores_guardados[estado] = valor
        return valor

    def valor_de_la_accion(self, estado, accion):
        """Nodo de AZAR: suma de (probabilidad * valor) de cada resultado posible del dado."""
        self.nodos_recorridos += 1
        valor_esperado = 0
        for probabilidad, nuevo_estado, _texto in self.juego.posibles_resultados(estado, accion):
            valor_esperado += probabilidad * self.valor_del_estado(nuevo_estado)
        return valor_esperado

    def valores_de_acciones(self, estado):
        """Devuelve [(accion, valor), ...] en el mismo orden de las tablas del enunciado."""
        return [(accion, self.valor_de_la_accion(estado, accion))
                for accion in self.juego.acciones_legales(estado)]


def elegir_accion(juego, estado, lista_accion_valor):
    """
    El PNJ elige la acción de MAYOR valor; la persona, la de MENOR valor.
    Si hay empate, se queda con la primera de la lista (orden de las tablas).
    """
    mejor_accion, mejor_valor = lista_accion_valor[0]
    for accion, valor in lista_accion_valor[1:]:
        if juego.juega_la_persona(estado):
            es_mejor = valor < mejor_valor
        else:
            es_mejor = valor > mejor_valor
        if es_mejor:
            mejor_accion, mejor_valor = accion, valor
    return mejor_accion


def lanzar_dado(posibles_resultados, generador_azar):
    """Elige un resultado al azar respetando sus probabilidades. Devuelve (nuevo_estado, texto)."""
    numero = generador_azar.random()          # número entre 0 y 1
    acumulado = 0.0
    for probabilidad, nuevo_estado, texto in posibles_resultados:
        acumulado += float(probabilidad)
        if numero < acumulado:
            break
    return nuevo_estado, texto


# ---------------------------------------------------------------
# Jugadores para los experimentos. Cada uno es una función: estado -> acción
# ---------------------------------------------------------------

def crear_jugador_minimax(juego, minimax):
    def jugador(estado):
        return elegir_accion(juego, estado, minimax.valores_de_acciones(estado))
    return jugador


def crear_jugador_azar(juego, generador_azar):
    def jugador(estado):
        return generador_azar.choice(juego.acciones_legales(estado))
    return jugador


def crear_jugador_voraz(juego):
    """Voraz: solo mira el efecto inmediato de su acción, sin pensar en los turnos siguientes."""
    def valor_inmediato(estado):
        resultado = juego.resultado_final(estado)
        if resultado is not None:
            return 1000 * resultado          # ganar o perder pesa muchísimo
        return juego.ventaja_inmediata(estado)

    def jugador(estado):
        lista_accion_valor = []
        for accion in juego.acciones_legales(estado):
            valor_esperado = 0
            for probabilidad, nuevo_estado, _texto in juego.posibles_resultados(estado, accion):
                valor_esperado += probabilidad * valor_inmediato(nuevo_estado)
            lista_accion_valor.append((accion, valor_esperado))
        return elegir_accion(juego, estado, lista_accion_valor)
    return jugador
