# UD6. Práctica integradora: batalla naval con colecciones

*Este repositorio procede de la [plantilla de la tarea](https://github.com/larsvontrier/esp-plantilla-ud6).*


Los **archivos `ENUNCIADO.md` y `.gitignore` y las carpetas `.github` y `tests` forman parte de la plantilla y no debéis modificarlos**. Vuestro trabajo debéis realizarl en los archivos:

- `batalla_naval.py`, que tendréis que crear.
- `INFORME.md`.
- `requirements.txt`.


## Requisitos previos

1. Comprobar que este **repositorio** es **privado** y que está en vuestra cuenta personal, con el nombre `5098-ud5-<usuario>` (sin el signo `<` ni el signo `>`), **donde `usuario` es el nombre de vuestra cuenta de GitHub**, recordarlo.
2. Invitar como colaborador a la cuenta del profesorado (`larsvontrier`, la misma de la plantilla), indicada en el aula virtual: **Settings**, **Collaborators**, **Add people**.
3. **Clonad el repositorio en el equipo y trabajar siempre dentro de la carpeta clonada**.
4. **Cread el entorno virtual dentro de la carpeta con `python -m venv .venv`**, activadlo e **instalad pycodestyle** con `python -m pip install pycodestyle`. Después generad `requirements.txt`. En PowerShell, para que quede en UTF-8: `python -m pip freeze | Out-File -Encoding utf8 requirements.txt`.


## Enunciado

Vamos a escribir `batalla_naval.py`, un script que juega una partida de [hundir la flota](https://es.wikipedia.org/wiki/Batalla_naval_(juego)) en un tablero de 8 x 8 y presenta su resultado. Lo interesante no es el juego, sino decidir con qué colección representamos cada elemento. Podéis recorrer las colecciones con `for`, pero **no hacen falta `if` ni `while`**: las operaciones de conjuntos resuelven todas las decisiones de la partida.

1. **Datos**. Las columnas del tablero son las letras `"ABCDEFGH"` y las filas, los números del 1 al 8. La flota se da en notación de tablero, con cuatro barcos que llevan el nombre de científicas del mar, escrito tal cual:

   | Barco | Casillas |
   |---|---|
   | Marie Tharp | B2, B3, B4, B5 |
   | Sylvia Earle | D4, E4, F4 |
   | Ángeles Alvariño | G6, G7, G8 |
   | Rachel Carson | A8, B8 |

2. **Representación**. Cada casilla se convierte en una **tupla** `(fila, columna)` de enteros que empiezan en 0 (así, `"B2"` pasa a `(1, 1)`), con los métodos de cadena y la conversión a `int`. Cada barco es un **`frozenset`** de casillas, y la flota, un **diccionario** con el nombre del barco como clave.
3. **Disparos**. Se leen en una sola línea con `input()`, separados por espacios, y se admiten en minúsculas (`upper()` y `split()`). Se guardan en una **lista**, que conserva el orden y los repetidos, y en un **conjunto**, que permite operar. Para la prueba: `B2 b3 C5 D4 E4 F4 B4 B5 H1 B3 A8 G6`.
4. **Resultado**, alineado en columnas con cadenas formateadas, con estas etiquetas:
   - `Disparos realizados`, `Disparos distintos` y `Disparos repetidos`.
   - `Casillas de agua`, en orden alfabético y separadas por comas (`sorted()` y `join()`).
   - `Porcentaje de acierto`, con un decimal: casillas tocadas entre disparos distintos.
   - Una línea por barco con su nombre, cuántas casillas tiene tocadas (por ejemplo, `3 de 4`) y si está hundido (`True` o `False`), que es una relación de subconjunto.
   - `Flota sin solapamientos`, con `True` si ningún barco comparte casilla con otro.
   - El **tablero**: una cabecera con las letras y ocho filas numeradas con `~` (sin disparo), `o` (agua) y `X` (tocado). El tablero es una lista de listas en la que **cada fila es una lista distinta**.
5. Docstring del módulo con el propósito del script, comentarios que expliquen las decisiones de representación y **ningún aviso de `pycodestyle batalla_naval.py`**.
6. Completad los cuatro apartados de `INFORME.md`: ejecución de la partida (salida completa con los disparos de prueba en un bloque de código y cómo habéis comprobado el resultado), elección de las colecciones (tabla de seis elementos como mínimo), referencias y errores (qué ocurre con `[["~"] * 8] * 8` y un error documentado) y conclusión (entre 80 y 250 palabras).

### Historial

- Al menos **tres commits propios**, repartidos a lo largo del trabajo y con mensajes descriptivos (por ejemplo, uno con los datos y la representación, otro con el resultado y el tablero, y otro con el informe). Un único commit final no se considera válido.

---

## Comprobaciones automáticas

Tras cada `git push`, GitHub Actions ejecuta las comprobaciones de la carpeta `tests`. El resultado aparece junto a cada commit en la página del repositorio: marca verde si se superan todas y cruz roja si alguna falla. La pestaña **Actions** indica cuál y por qué.

Las comprobaciones revisan la **forma** del trabajo (que el script se ejecute con los disparos de prueba y muestre el resultado esperado, que no use `if` ni `while`, que emplee `frozenset`, `split()`, `upper()`, `sorted()` y operaciones de conjuntos, que el tablero no repita la misma fila, que pase `pycodestyle`, que el informe tenga sus apartados, su tabla y sus bloques de código, y que el entorno virtual no se haya subido), no su calidad: **orientan, pero no califican**. También podéis ejecutarlas en vuestro equipo, con el entorno activado:

```bash
python -m pip install pytest pycodestyle
python -m pytest -v tests
```

Para probar el script sin teclear los disparos cada vez: `echo B2 b3 C5 D4 E4 F4 B4 B5 H1 B3 A8 G6 | python batalla_naval.py` (en PowerShell, `"B2 b3 C5 D4 E4 F4 B4 B5 H1 B3 A8 G6" | py batalla_naval.py`).


## Calificación

La práctica se evaluará con una de estas tres notas, igual que el resto de tareas opcionales del módulo:

| Nota | Criterio |
|:--:|---|
| **10** | Completa y correcta en lo esencial, aunque tenga detalles mejorables |
| **5** | Entregada y corregible, pero incompleta o con errores de fondo en algún apartado |
| **0** | No entregada, entregada fuera de plazo, imposible de corregir (repositorio inaccesible o hash que no figura en GitHub) o con copia |

Para decidir la nota revisaré la representación de cada elemento y la tabla que la justifica; el uso de las operaciones de conjuntos y de los métodos de cadena; el resultado de la partida y el tablero; la explicación de las referencias compartidas y el error documentado; la conclusión, y la presentación, el entorno y el uso de Git.

---

## Entrega

1. Enviad todo el trabajo con `git push` y comprobad con `git status` que la rama está al día con `origin/main`.
2. **Abrid la página del repositorio en GitHub y copiad el hash abreviado del último commit (siete caracteres)**. Si aparece en GitHub, está enviado.
3. Entregad en la tarea del aula virtual, antes de la fecha de cierre, un texto con estas dos líneas:

```text
Repositorio: https://github.com/usuario/5098-ud6-usuario
Commit: a1b2c3d
```

Debéis sustituir `usuario` por vuestro nombre de usuario de GitHub y `a1b2c3d` por el hash del commit que queráis entregar.

La versión corregida es la del commit indicado, aunque después se añadan otros. Si el plazo sigue abierto, la entrega se puede actualizar con un hash nuevo.
