# Proyecto: juego de rol con minimax con decisiones aleatorias
Opciones: 1 (La cripta del nigromante) y 3 (La guarida del dragon)
Requisitos: Python 3.8+ (solo libreria estandar)

Jugar:          python jugar.py          (elige 1 o 3, y una semilla; Enter = aleatoria)
Experimentos:   python experimentos.py   (los 3 experimentos, ambos juegos, ~6 segundos)
Verificar:      python verificar.py      (pruebas rapidas: ejemplo del enunciado, probabilidades, etc.)
Arbol a mano:   python arbol.py          (imprime el arbol de los 2 ultimos turnos para el informe)

Archivos:
  cripta.py, guarida.py  -> reglas de cada juego (no saben nada de minimax)
  ia.py                  -> minimax con nodos MAX, MIN y azar (no sabe nada de las reglas)
  jugar.py               -> interfaz de consola
  experimentos.py        -> los 3 experimentos
  verificar.py, arbol.py -> ayudas para comprobar y para el informe

Glosario rapido:
  vida     = puntos de vida (PV)
  turno    = turnos ya jugados (0 a 6); par juega la persona, impar el PNJ
  estado   = foto completa del juego en un momento (turno, vidas, posiciones, etc.)
  valor    = +1 si gana el PNJ, 0 empate, -1 si gana la persona
  nodo de azar = momento en que el dado decide; se promedia segun probabilidades
