"""Interfaz de consola: una persona juega contra el PNJ (que usa minimax)."""
import random
import time
import src.juegos.cripta as cripta
import src.juegos.guarida as guarida
from src.ia import Minimax, elegir_accion, lanzar_dado
from src.vista import describir_estado

JUEGOS = {1: cripta, 3: guarida}   # números de las opciones del enunciado


def pedir_opcion(mensaje, opciones_validas):
    """Pide un número hasta que esté entre las opciones válidas (un range o las claves de un dict)."""
    while True:
        texto = input(mensaje)
        if texto.isdigit() and int(texto) in opciones_validas:
            return int(texto)
        print("Opción no válida.")


def turno_de_la_persona(juego, acciones):
    print(f"Turno del {juego.PERSONA}:")
    for numero, accion in enumerate(acciones, 1):
        print(f"  {numero}. {accion}")
    opcion = pedir_opcion("Elige una acción: ", range(1, len(acciones) + 1))
    accion = acciones[opcion - 1]
    print(f"Elegiste: {accion}")
    return accion


def turno_del_pnj(juego, estado):
    print(f"Turno del {juego.PNJ} (PNJ), pensando...")
    minimax = Minimax(juego)
    inicio = time.perf_counter()
    lista_accion_valor = minimax.valores_de_acciones(estado)
    accion = elegir_accion(juego, estado, lista_accion_valor)
    tiempo = time.perf_counter() - inicio

    for accion_posible, valor in lista_accion_valor:
        print(f"  {accion_posible:<16} valor = {str(valor):>6}  ({float(valor):+.3f})")
    print(f"El PNJ elige: {accion} | nodos recorridos: {minimax.nodos_recorridos} "
          f"| tiempo: {tiempo:.4f} s")
    return accion


def main():
    print("=== Juego de rol con minimax ===")
    for numero, juego in JUEGOS.items():
        print(f"  {numero}. {juego.NOMBRE}")
    juego = JUEGOS[pedir_opcion("Escenario: ", JUEGOS)]

    texto = input("Semilla de los dados (Enter = aleatoria): ").strip()
    semilla = int(texto) if texto.isdigit() else random.randint(0, 9999)
    print(f"Semilla usada: {semilla}")
    generador_azar = random.Random(semilla)

    estado = juego.estado_inicial()
    while juego.resultado_final(estado) is None:
        print("\n" + "-" * 70)
        print(describir_estado(juego, estado))

        if juego.juega_la_persona(estado):
            accion = turno_de_la_persona(juego, juego.acciones_legales(estado))
        else:
            accion = turno_del_pnj(juego, estado)

        estado, texto_dado = lanzar_dado(juego.posibles_resultados(estado, accion), generador_azar)
        print(f"Resultado del dado: {texto_dado}")

    print("\n" + "=" * 70)
    print(describir_estado(juego, estado))
    resultado = juego.resultado_final(estado)
    if resultado == 1:
        print(f"GANA el {juego.PNJ} (PNJ)")
    elif resultado == -1:
        print(f"GANAS tú ({juego.PERSONA})")
    else:
        print("EMPATE")


if __name__ == "__main__":
    main()
