"""
Comprobaciones automaticas de la practica integradora de la UD6.

Se ejecutan en GitHub Actions tras cada push. Revisan la forma del trabajo
(script, salida, estilo, entorno, informe e historial), no su calidad: una
comprobacion superada no garantiza la calificacion, que pone el profesorado.

Para ejecutarlas en el equipo, con el entorno virtual activado:
    python -m pip install pytest pycodestyle
    python -m pytest -v tests
"""

import ast
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "batalla_naval.py"
INFORME = RAIZ / "INFORME.md"
REQUISITOS = RAIZ / "requirements.txt"
COMMITS_PROPIOS = 3  # sin contar el commit inicial que crea la plantilla
DISPAROS_PRUEBA = "B2 b3 C5 D4 E4 F4 B4 B5 H1 B3 A8 G6"
PROHIBIDAS = (ast.If, ast.IfExp, ast.While, ast.Try, ast.With, ast.Match)

# resultado esperado con los disparos de prueba
HUNDIDOS = {"Marie Tharp": True, "Sylvia Earle": True,
            "Ángeles Alvariño": False, "Rachel Carson": False}

APARTADOS = {
    1: "Ejecución de la partida",
    2: "Elección de las colecciones",
    3: "Referencias y errores",
    4: "Conclusión",
}

# marcas de un entorno virtual entre los archivos versionados
MARCAS_ENTORNO = ("pyvenv.cfg",)
CARPETAS_ENTORNO = (".venv", "venv", "site-packages", "conda-meta")
SCRIPTS_ACTIVACION = ("Scripts/activate", "bin/activate")


def git(*args):
    proceso = subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True)
    return proceso.stdout.strip()


def leer_script():
    assert SCRIPT.is_file(), "Falta el archivo batalla_naval.py en la raíz del repositorio."
    return SCRIPT.read_text(encoding="utf-8-sig")


def arbol():
    try:
        return ast.parse(leer_script())
    except SyntaxError as error:
        pytest.fail(f"batalla_naval.py tiene un error de sintaxis en la línea {error.lineno}: {error.msg}")


def nodos(tipo):
    return [n for n in ast.walk(arbol()) if isinstance(n, tipo)]


def nombre_llamada(nodo):
    funcion = nodo.func
    if isinstance(funcion, ast.Name):
        return funcion.id
    if isinstance(funcion, ast.Attribute):
        return funcion.attr
    return ""


def llamadas(nombre):
    return [n for n in nodos(ast.Call) if nombre_llamada(n) == nombre]


def ejecutar_script():
    leer_script()
    return subprocess.run([sys.executable, SCRIPT.name], cwd=RAIZ, input=DISPAROS_PRUEBA + "\n",
                          capture_output=True, text=True, encoding="utf-8", timeout=30)


def salida():
    return ejecutar_script().stdout


def lineas_con(texto, clave):
    return [l for l in texto.splitlines() if clave.lower() in l.lower()]


def filas_del_tablero(texto):
    return [l for l in texto.splitlines() if re.fullmatch(r"\s*[1-8](\s+[~oX]){8}\s*", l)]


def leer_texto(ruta):
    datos = ruta.read_bytes()
    if datos[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return datos.decode("utf-16")
    return datos.decode("utf-8-sig", errors="replace")


def leer_informe():
    assert INFORME.is_file(), "Falta el archivo INFORME.md."
    return re.sub(r"<!--.*?-->", "", leer_texto(INFORME), flags=re.DOTALL)


def apartados():
    partes = re.split(r"^##\s+(\d+)\.", leer_informe(), flags=re.MULTILINE)
    return {int(partes[i]): partes[i + 1] for i in range(1, len(partes) - 1, 2)}


def filas_de_tabla(texto):
    """Filas de datos de las tablas Markdown (sin cabecera ni separador)."""
    filas = [l.strip() for l in texto.splitlines() if l.strip().startswith("|")]
    separadores = sum(1 for f in filas if re.fullmatch(r"\|[\s:|-]+\|?", f))
    return max(len(filas) - 2 * separadores, 0)


def bloques_de_codigo(texto):
    return re.findall(r"```[^\n]*\n(.*?)```", texto, flags=re.DOTALL)


def sin_bloques(texto):
    return re.sub(r"```.*?```", " ", texto, flags=re.DOTALL)


def palabras(texto):
    return len(re.findall(r"\w+", texto))


# Script: ejecucion y salida

def test_script_se_ejecuta():
    proceso = ejecutar_script()
    assert proceso.returncode == 0, (
        f"batalla_naval.py termina con error con los disparos de prueba:\n" + proceso.stderr[-800:]
    )


def test_recuento_de_disparos():
    texto = salida()
    for clave, valor in (("realizados", 12), ("distintos", 11), ("repetidos", 1)):
        lineas = lineas_con(texto, clave)
        assert lineas and re.search(rf"\b{valor}\b", lineas[0]), (
            f"La línea de disparos {clave} debe mostrar {valor} con los disparos de prueba."
        )


def test_agua_y_porcentaje():
    texto = salida()
    assert "C5, H1" in texto, "Las casillas de agua deben aparecer en orden alfabético y separadas por comas: C5, H1."
    assert "81.8" in texto, "El porcentaje de acierto (81.8 con un decimal) no aparece en la salida."


def test_estado_de_los_barcos():
    texto = salida()
    for nombre, hundido in HUNDIDOS.items():
        lineas = lineas_con(texto, nombre)
        assert lineas, f"Falta la línea del barco «{nombre}» en la salida."
        assert str(hundido) in lineas[-1], f"El barco «{nombre}» debe aparecer como hundido: {hundido}."


def test_flota_sin_solapamientos():
    lineas = lineas_con(salida(), "solap")
    assert lineas and "True" in lineas[0], "Falta la comprobación de que los barcos no se solapan (debe dar True)."


def test_tablero():
    texto = salida()
    assert re.search(r"A\s+B\s+C\s+D\s+E\s+F\s+G\s+H", texto), "Falta la cabecera de columnas del tablero (A B C D E F G H)."
    filas = filas_del_tablero(texto)
    assert len(filas) == 8, f"El tablero debe tener ocho filas numeradas con ~, o y X; se han encontrado {len(filas)}."
    marcas = "".join(f.split(maxsplit=1)[1] for f in filas)
    assert marcas.count("X") == 9 and marcas.count("o") == 2, (
        "El tablero debe marcar 9 casillas tocadas (X) y 2 de agua (o) con los disparos de prueba."
    )


# Script: construcciones

def test_docstring_del_modulo():
    doc = ast.get_docstring(arbol())
    assert doc and palabras(doc) >= 15, "Falta la cadena de documentación del módulo, o es demasiado breve."


def test_sin_decisiones():
    encontradas = sorted({type(n).__name__ for n in nodos(PROHIBIDAS)})
    assert not encontradas, (
        "La práctica se resuelve sin if ni while: las operaciones de conjuntos sustituyen a las decisiones. "
        "Se han encontrado: " + ", ".join(encontradas)
    )


def test_recorrido_con_for():
    assert nodos(ast.For), "Recorred la flota o el tablero con un bucle for."


def test_colecciones_y_metodos():
    for nombre in ("frozenset", "split", "upper", "sorted"):
        assert llamadas(nombre), f"El script debe usar {nombre}() (consultad el apartado «Datos» del enunciado)."


def test_operaciones_de_conjuntos():
    binarias = [n for n in nodos(ast.BinOp) if isinstance(n.op, (ast.BitAnd, ast.BitOr, ast.Sub))]
    binarias += [n for n in nodos(ast.AugAssign) if isinstance(n.op, (ast.BitAnd, ast.BitOr, ast.Sub))]
    metodos = [n for n in nodos(ast.Call)
               if nombre_llamada(n) in ("intersection", "union", "difference", "issubset", "isdisjoint")]
    subconjuntos = [n for n in nodos(ast.Compare) if any(isinstance(o, (ast.LtE, ast.GtE)) for o in n.ops)]
    assert len(binarias) + len(metodos) >= 2 and (subconjuntos or llamadas("issubset")), (
        "Las decisiones se resuelven con operaciones de conjuntos: intersección o diferencia para tocados y agua, "
        "y la relación de subconjunto (<=) para saber si un barco está hundido."
    )


def test_tablero_sin_filas_compartidas():
    trampas = [n.lineno for n in nodos(ast.BinOp)
               if isinstance(n.op, ast.Mult) and isinstance(n.left, ast.List)
               and any(isinstance(e, (ast.List, ast.BinOp)) for e in n.left.elts)]
    assert not trampas, (
        f"El tablero se crea con [[...] * 8] * 8 (línea {trampas[0] if trampas else ''}): "
        "las ocho filas serían la misma lista. Cread cada fila nueva (apartados 2.8 y 10 de la unidad)."
    )


def test_pycodestyle_sin_avisos():
    if not shutil.which("pycodestyle"):
        pytest.skip("pycodestyle no está instalado en este entorno: pip install pycodestyle")
    proceso = subprocess.run(["pycodestyle", "--max-line-length=79", SCRIPT.name],
                             cwd=RAIZ, capture_output=True, text=True)
    assert proceso.returncode == 0, "pycodestyle encuentra avisos en batalla_naval.py:\n" + proceso.stdout[-800:]


# Entorno del proyecto

def test_requirements():
    assert REQUISITOS.is_file(), "Falta requirements.txt (generado con el entorno virtual activado)."
    assert re.search(r"^pycodestyle\b", leer_texto(REQUISITOS), flags=re.MULTILINE | re.I), (
        "requirements.txt debe incluir pycodestyle, instalado en el entorno virtual del proyecto."
    )


def test_entorno_virtual_no_versionado():
    sospechosas = []
    for ruta in git("ls-files", "-z").split("\0"):
        partes = ruta.split("/")
        if ruta and (partes[-1] in MARCAS_ENTORNO
                     or any(c in partes[:-1] for c in CARPETAS_ENTORNO)
                     or any(ruta == s or ruta.endswith("/" + s) for s in SCRIPTS_ACTIVACION)):
            sospechosas.append(ruta)
    assert not sospechosas, (
        f"Hay {len(sospechosas)} archivos de un entorno virtual en el repositorio (por ejemplo: "
        f"{', '.join(sospechosas[:3])}). Se retiran con git rm -r --cached <carpeta> y el entorno se crea "
        "con python -m venv .venv, que el .gitignore ya excluye."
    )


# Informe

def test_estan_los_cuatro_apartados():
    encontrados = apartados()
    faltan = [f"{n}. {t}" for n, t in APARTADOS.items() if n not in encontrados]
    assert not faltan, "Faltan apartados numerados en INFORME.md: " + "; ".join(faltan)


@pytest.mark.parametrize("numero", list(APARTADOS))
def test_apartado_completado(numero):
    texto = apartados().get(numero, "")
    nombre = f"{numero}. {APARTADOS[numero]}"
    assert "_Pendiente._" not in texto, f"El apartado «{nombre}» sigue marcado como pendiente."
    assert palabras(texto) >= 20, f"El apartado «{nombre}» está vacío o es demasiado breve."


def test_salida_copiada():
    bloques = "\n".join(bloques_de_codigo(apartados().get(1, "")))
    assert "81.8" in bloques and filas_del_tablero(bloques), (
        "El apartado 1 debe recoger, en un bloque de código, la salida completa con los disparos de prueba, tablero incluido."
    )


def test_tabla_de_colecciones():
    texto = apartados().get(2, "")
    filas = filas_de_tabla(texto)
    assert filas >= 6, f"La tabla de colecciones debe tener al menos seis filas; tiene {filas}."
    for tipo in ("tuple", "list", "dict", "set", "frozenset"):
        assert re.search(rf"\b{tipo}\b", texto), f"La tabla de colecciones debe incluir algún elemento de tipo {tipo}."


def test_referencias_y_errores():
    texto = apartados().get(3, "")
    assert len(bloques_de_codigo(texto)) >= 2, "El apartado 3 debe incluir al menos dos bloques de código."
    assert re.search(r"\*\s*8", texto), "El apartado 3 debe explicar qué ocurre al crear el tablero con [[...] * 8] * 8."
    assert re.search(r"TypeError|ValueError|KeyError|IndexError", texto), (
        "El apartado 3 debe recoger un error (TypeError, ValueError, KeyError o IndexError) con su mensaje exacto."
    )


def test_conclusion_extension():
    n = palabras(sin_bloques(apartados().get(4, "")))
    assert 80 <= n <= 280, f"La conclusión debe tener entre 80 y 250 palabras, aproximadamente; tiene {n}."


# Historial

def test_historial():
    total = int(git("rev-list", "--count", "HEAD") or 0)
    propios = total - 1
    assert propios >= COMMITS_PROPIOS, (
        f"Se esperan al menos {COMMITS_PROPIOS} commits propios, repartidos a lo largo del trabajo; hay {propios}."
    )
