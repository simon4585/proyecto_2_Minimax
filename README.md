# Proyecto 2: juego de rol con minimax con decisiones aleatorias

## Integrantes

| Nombre | Código |
|---|---|
| Simón David Tarazona Melo | 202459421 |
| Valentina Valencia López | 202459626 |
| Aura María Pelaez Luna | 202459422 |

## Descripción

Juego de rol por consola en el que una persona juega contra un PNJ. El PNJ decide con **minimax con nodos de azar** (expectiminimax): recorre el árbol completo desde el estado actual hasta el final de la partida (máximo 6 turnos), sin cortar por profundidad y sin función de evaluación.

Opciones implementadas:

1. **La cripta del nigromante** (paladín contra nigromante)
3. **La guarida del dragón** (pícaro contra guardián)

## Requisitos

- Python 3.8 o superior.
- Solo biblioteca estándar (`random`, `time`, `fractions`, `collections`). No hay que instalar nada.

## Cómo ejecutar

Todos los comandos se ejecutan **desde la carpeta raíz del proyecto**:

| Qué | Comando |
|---|---|
| Jugar | `python main.py` |
| Los 3 experimentos (ambos juegos, unos segundos) | `python -m scripts.experimentos` |
| Árbol de los dos últimos turnos (para el informe) | `python -m scripts.arbol` |
| Pruebas rápidas | `python -m tests.verificar` |

Para guardar los resultados de los experimentos en un archivo (PowerShell):

```powershell
python -m scripts.experimentos | Out-File -Encoding utf8 resultados.txt
```

## Cómo se juega

1. Se elige el escenario (`1` o `3`) y una semilla para los dados (Enter = semilla aleatoria). Con la misma semilla y las mismas decisiones de la persona, la partida se repite igual.
2. En su turno, la persona ve la lista numerada de acciones legales y elige una.
3. En cada turno se muestra el estado, la acción elegida y el resultado del dado.
4. En el turno del PNJ también se muestra el valor de cada acción posible, la acción elegida, los nodos recorridos y el tiempo. Si hay empate entre acciones, el PNJ escoge la primera según el orden de las tablas del enunciado.

## Estructura del proyecto

```
proyecto_2_minimax/
├── main.py              # punto de entrada del juego
├── README.md
├── .gitignore
├── src/
│   ├── ia.py            # minimax con nodos MAX, MIN y azar (no conoce las reglas)
│   ├── consola.py       # interfaz de consola (entrada y salida)
│   ├── vista.py         # cómo se muestra el estado de cada juego
│   └── juegos/
│       ├── cripta.py    # reglas de la opción 1 (no conoce minimax)
│       └── guarida.py   # reglas de la opción 3 (no conoce minimax)
├── scripts/
│   ├── experimentos.py  # los 3 experimentos
│   └── arbol.py         # imprime el árbol de los 2 últimos turnos
└── tests/
    └── verificar.py     # pruebas: ejemplo del enunciado, probabilidades, etc.
```

## Diseño

La lógica del juego, la IA y la interfaz están separadas:

- **Reglas (`src/juegos/`)**: cada juego ofrece `estado_inicial`, `juega_la_persona`, `acciones_legales`, `posibles_resultados` y `resultado_final`. El estado es una tupla con nombre (`namedtuple`) que no se modifica, solo se copia con cambios.
- **IA (`src/ia.py`)**: solo usa esas funciones, así que funciona con cualquier juego que las tenga.
  - Nodo MAX (juega el PNJ): el mayor valor entre sus acciones.
  - Nodo MIN (juega la persona): el menor valor entre sus acciones.
  - Nodo de AZAR (decide el dado): suma de `probabilidad × valor` de cada resultado.
  - Las probabilidades son `Fraction` (exactas); nunca se estiman lanzando dados.
  - Con `usar_memoria=True` se guardan valores de estados repetidos para ir más rápido. No cambia ningún resultado; el juego la tiene apagada y los experimentos la encienden.
- **Interfaz (`src/consola.py` y `src/vista.py`)**: pide datos, muestra el estado y los valores del PNJ.

El jugador voraz de los experimentos usa `ventaja_inmediata` de cada juego. Esa función solo la usa el voraz; el minimax nunca la usa.

## Experimentos

1. **Valores iniciales**: valor del estado inicial y de cada primera acción de la persona, con la mejor acción para ella y quién tiene ventaja.
2. **Minimax contra minimax**: 10 000 partidas; el promedio de los resultados debe acercarse al valor del estado inicial.
3. **Tres PNJ (minimax, voraz, azar) contra dos personas simuladas (azar, voraz)**: 1 000 partidas por combinación, con victorias, empates y derrotas desde el punto de vista del PNJ.

## Glosario

- **PV / vida**: puntos de vida.
- **turno**: turnos ya jugados (0 a 6); los pares juega la persona y los impares el PNJ.
- **estado**: foto completa del juego en un momento (turno, vidas, posiciones, etc.).
- **valor**: desde el punto de vista del PNJ: +1 si gana el PNJ, 0 si hay empate, −1 si gana la persona.
- **nodo de azar**: momento en que decide el dado; su valor es el promedio ponderado por las probabilidades.