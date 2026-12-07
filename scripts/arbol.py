"""
Imprime el árbol de los dos últimos turnos de una partida real (para el informe).
Ejecutar: python arbol.py            (escoge el juego y la semilla)

Juega una partida con la persona simulada al azar y el PNJ con minimax.
Al llegar al turno 5 (índice 4) imprime el árbol que queda: turno de la persona (MIN),
sus dados (AZAR), turno del PNJ (MAX) y sus dados (AZAR).
"""
import random
import src.juegos.cripta as cripta
import src.juegos.guarida as guarida
from src.ia import Minimax, elegir_accion, lanzar_dado, crear_jugador_azar
from src.vista import describir_estado

JUEGOS = {1: cripta, 3: guarida}


def imprimir_arbol(juego, minimax, estado, sangria=""):
    """Imprime el nodo del estado y, debajo, cada acción con sus ramas de azar."""
    resultado = juego.resultado_final(estado)
    if resultado is not None:
        print(f"{sangria}FIN: valor {resultado}")
        return
    tipo = "MIN (persona)" if juego.juega_la_persona(estado) else "MAX (PNJ)"
    print(f"{sangria}{tipo} -> valor {minimax.valor_del_estado(estado)}")
    for accion in juego.acciones_legales(estado):
        print(f"{sangria}  [{accion}]  AZAR -> valor {minimax.valor_de_la_accion(estado, accion)}")
        for probabilidad, nuevo, texto in juego.posibles_resultados(estado, accion):
            print(f"{sangria}    P={probabilidad}  {texto}  ({describir_estado(juego, estado)})")
            imprimir_arbol(juego, minimax, nuevo, sangria + "        ")


if __name__ == "__main__":
    numero = int(input("Juego (1 = cripta, 3 = guarida): "))
    juego = JUEGOS[numero]
    semilla = int(input("Semilla: "))
    generador = random.Random(semilla)
    minimax = Minimax(juego, usar_memoria=True)
    persona = crear_jugador_azar(juego, generador)

    estado = juego.estado_inicial()
    while estado.turno < 4 and juego.resultado_final(estado) is None:                      # se juegan los primeros 4 turnos
        if juego.juega_la_persona(estado):
            accion = persona(estado)
        else:
            accion = elegir_accion(juego, estado, minimax.valores_de_acciones(estado))
        print(f"{describir_estado(juego, estado)}  ->  {accion}")
        estado, texto = lanzar_dado(juego.posibles_resultados(estado, accion), generador)
        print(f"    {texto}")

    print("\n=== Árbol de los dos últimos turnos ===")
    print(describir_estado(juego, estado))
    imprimir_arbol(juego, minimax, estado)
