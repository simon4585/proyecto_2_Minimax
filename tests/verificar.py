"""Pruebas rápidas para comprobar que el proyecto cumple. Ejecutar: python verificar.py"""
from fractions import Fraction as F
import src.juegos.cripta as cripta
import src.juegos.guarida as guarida
from src.ia import Minimax


def probar_ejemplo_del_enunciado():
    """Sección 3.1 del enunciado: turno 6, paladín 10 PV, nigromante 7 PV, sin escudos, con Drenar."""
    estado = cripta.Estado(turno=5, vida_paladin=10, vida_nigromante=7, escudo_paladin=False,
                           escudo_nigromante=False, pocion_disponible=False, drenar_disponible=True)
    valores = dict(Minimax(cripta).valores_de_acciones(estado))
    esperado = {"Rayo": F(-1, 4), "Maldición": F(0), "Escudo": F(-1), "Drenar vida": F(1, 2)}
    assert valores == esperado, valores
    print("OK  ejemplo del enunciado (Rayo -1/4, Maldición 0, Escudo -1, Drenar +1/2)")


def probar_probabilidades(juego):
    """En todos los nodos de azar alcanzables las probabilidades deben sumar exactamente 1."""
    vistos = set()
    por_revisar = [juego.estado_inicial()]
    nodos_de_azar = 0
    while por_revisar:
        estado = por_revisar.pop()
        if estado in vistos or juego.resultado_final(estado) is not None:
            continue
        vistos.add(estado)
        for accion in juego.acciones_legales(estado):
            ramas = juego.posibles_resultados(estado, accion)
            assert sum(p for p, _, _ in ramas) == 1, (estado, accion)
            nodos_de_azar += 1
            por_revisar += [nuevo for _, nuevo, _ in ramas]
    print(f"OK  {juego.NOMBRE}: {nodos_de_azar} nodos de azar, todas las probabilidades suman 1")


def probar_memoria_no_cambia_el_valor(juego):
    """Con y sin memoria el valor del estado inicial debe ser el mismo."""
    sin = Minimax(juego, usar_memoria=False)
    con = Minimax(juego, usar_memoria=True)
    inicial = juego.estado_inicial()
    valor_sin, valor_con = sin.valor_del_estado(inicial), con.valor_del_estado(inicial)
    assert valor_sin == valor_con
    print(f"OK  {juego.NOMBRE}: valor {valor_sin} "
          f"(sin memoria {sin.nodos_recorridos} nodos, con memoria {con.nodos_recorridos})")


def probar_escudo():
    assert cripta.recibir_dano(10, True, 4) == (9, False, 1)    # 4 - 3 = 1 de daño, escudo gastado
    assert cripta.recibir_dano(10, True, 2) == (10, False, 0)   # el daño no baja de 0
    assert cripta.recibir_dano(10, True, 0) == (10, True, 0)    # sin daño el escudo no se gasta
    print("OK  escudo: reduce 3 (mínimo 0) y se gasta solo si hubo daño")


if __name__ == "__main__":
    probar_ejemplo_del_enunciado()
    probar_escudo()
    for juego in (cripta, guarida):
        probar_probabilidades(juego)
        probar_memoria_no_cambia_el_valor(juego)
    print("Todo en orden.")
