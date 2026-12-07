"""Los tres experimentos del proyecto. Ejecutar: python experimentos.py"""
import random
import src.juegos.cripta as cripta
import src.juegos.guarida as guarida
from src.ia import (Minimax, lanzar_dado,
                crear_jugador_minimax, crear_jugador_azar, crear_jugador_voraz)

SEMILLA = 42


def jugar_partida(juego, jugador_persona, jugador_pnj, generador_azar):
    """Simula una partida completa. Devuelve el resultado final: +1 (gana PNJ), 0 o -1 (gana persona)."""
    estado = juego.estado_inicial()
    while juego.resultado_final(estado) is None:
        if juego.juega_la_persona(estado):
            accion = jugador_persona(estado)
        else:
            accion = jugador_pnj(estado)
        estado, _texto = lanzar_dado(juego.posibles_resultados(estado, accion), generador_azar)
    return juego.resultado_final(estado)


def experimento_1(juego):
    """Valor del estado inicial y de cada primera acción de la persona."""
    minimax = Minimax(juego, usar_memoria=True)
    estado = juego.estado_inicial()
    valor_inicial = minimax.valor_del_estado(estado)
    print(f"Valor del estado inicial: {valor_inicial} = {float(valor_inicial):+.4f}")

    lista_accion_valor = minimax.valores_de_acciones(estado)
    for accion, valor in lista_accion_valor:
        print(f"  {accion:<16} {str(valor):>12} = {float(valor):+.4f}")

    mejor_accion, _ = min(lista_accion_valor, key=lambda par: par[1])   # la persona busca el menor valor
    print(f"Mejor primera acción de la persona: {mejor_accion}")
    if valor_inicial > 0:
        print("Ventaja: el PNJ")
    elif valor_inicial < 0:
        print("Ventaja: la persona")
    else:
        print("Ventaja: nadie (equilibrio)")


def experimento_2(juego, cantidad_partidas=10000):
    """Minimax contra minimax: el promedio debe parecerse al valor del estado inicial."""
    generador_azar = random.Random(SEMILLA)
    minimax = Minimax(juego, usar_memoria=True)
    jugador = crear_jugador_minimax(juego, minimax)

    suma_resultados = 0
    for _ in range(cantidad_partidas):
        suma_resultados += jugar_partida(juego, jugador, jugador, generador_azar)

    valor_teorico = minimax.valor_del_estado(juego.estado_inicial())
    print(f"Valor del estado inicial (teórico): {float(valor_teorico):+.4f}")
    promedio = suma_resultados / cantidad_partidas
    print(f"Promedio de {cantidad_partidas} partidas minimax vs minimax: {promedio:+.4f}")
    print(f"Diferencia con el valor teórico: {abs(promedio - float(valor_teorico)):.4f} "
          f"(con {cantidad_partidas} partidas es normal una diferencia de hasta ~{2 / cantidad_partidas ** 0.5:.2f})")


def experimento_3(juego, partidas_por_combinacion=1000):
    """Tres PNJ contra dos personas simuladas. Resultados desde el punto de vista del PNJ."""
    generador_azar = random.Random(SEMILLA)
    minimax = Minimax(juego, usar_memoria=True)
    pnjs = {"Minimax": crear_jugador_minimax(juego, minimax),
            "Voraz": crear_jugador_voraz(juego),
            "Azar": crear_jugador_azar(juego, generador_azar)}
    personas = {"Azar": crear_jugador_azar(juego, generador_azar),
                "Voraz": crear_jugador_voraz(juego)}

    print(f"{'PNJ':<8} {'Persona':<8} {'Victorias':>10} {'Empates':>8} {'Derrotas':>9}   (del PNJ)")
    for nombre_pnj, jugador_pnj in pnjs.items():
        for nombre_persona, jugador_persona in personas.items():
            resultados = [jugar_partida(juego, jugador_persona, jugador_pnj, generador_azar)
                          for _ in range(partidas_por_combinacion)]
            print(f"{nombre_pnj:<8} {nombre_persona:<8} {resultados.count(1):>10} "
                  f"{resultados.count(0):>8} {resultados.count(-1):>9}")


if __name__ == "__main__":
    for juego in (cripta, guarida):
        print("\n" + "#" * 70 + f"\n# {juego.NOMBRE}\n" + "#" * 70)
        print("\n--- Experimento 1: valores iniciales ---")
        experimento_1(juego)
        print("\n--- Experimento 2: minimax vs minimax ---")
        experimento_2(juego)
        print("\n--- Experimento 3: tres PNJ contra dos personas ---")
        experimento_3(juego)
