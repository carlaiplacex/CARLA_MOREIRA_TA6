# Taller Tipo Encargo Semana 6 - Desarrollo web con Flask
# Estudiante: Carla Moreira
#
# Aplicación con un menú principal y dos ejercicios:
#   Ejercicio 1: promedio de 3 notas y estado de aprobación.
#   Ejercicio 2: nombre con mayor cantidad de letras.
# Además guarda un historial de los cálculos en una lista en memoria.

from flask import Flask, render_template, request, redirect, url_for, abort

app = Flask(__name__)

# Historial guardado en memoria (lista de diccionarios).
# Como no hay base de datos, se vacía cada vez que se detiene el servidor.
historial = []

NOTA_MINIMA = 10
NOTA_MAXIMA = 70
NOTA_APROBACION = 40
ASISTENCIA_MINIMA = 75


# ---------------------------------------------------------------------------
# Funciones de cálculo y validación
# ---------------------------------------------------------------------------

def convertir_numero(texto):
    """Convierte el texto de una caja a número. Acepta coma o punto decimal.
    Devuelve None si el texto no es un número."""
    texto = texto.strip().replace(",", ".")
    try:
        return float(texto)
    except ValueError:
        return None


def validar_rango(valor, minimo, maximo):
    """Revisa que un número esté dentro del rango permitido."""
    return valor is not None and minimo <= valor <= maximo


def calcular_promedio(notas):
    """Promedio simple de una lista de notas, redondeado a un decimal."""
    return round(sum(notas) / len(notas), 1)


def determinar_estado(promedio, asistencia):
    """Aprueba solo si se cumplen las dos condiciones del enunciado."""
    if promedio >= NOTA_APROBACION and asistencia >= ASISTENCIA_MINIMA:
        return "APROBADO"
    return "REPROBADO"


def contar_letras(nombre):
    """Cuenta solo las letras del nombre (no cuenta espacios ni otros signos)."""
    return sum(1 for caracter in nombre if caracter.isalpha())


def buscar_nombres_mas_largos(nombres):
    """Devuelve los nombres con más letras y esa cantidad.
    Si hay empate, devuelve todos los nombres empatados."""
    mayor = max(contar_letras(nombre) for nombre in nombres)
    ganadores = [nombre for nombre in nombres if contar_letras(nombre) == mayor]
    return ganadores, mayor


def agregar_al_historial(ejercicio, datos, resultado):
    """Guarda un registro nuevo en la lista del historial."""
    historial.append({
        "ejercicio": ejercicio,
        "datos": datos,
        "resultado": resultado,
    })


# ---------------------------------------------------------------------------
# Rutas
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    """Menú principal con los dos botones."""
    return render_template("index.html")


@app.route("/inicio")
def inicio():
    """Ruta alternativa que redirige al menú principal."""
    return redirect(url_for("index"))


@app.route("/ejercicio1", methods=["GET", "POST"])
def ejercicio1():
    """Formulario de notas. Con GET muestra el formulario vacío y con POST
    procesa las notas y la asistencia."""
    valores = {"nota1": "", "nota2": "", "nota3": "", "asistencia": ""}
    errores = []
    promedio = None
    estado = None

    if request.method == "POST":
        # Se leen los datos en el mismo orden en que la persona los ingresa
        for campo in valores:
            valores[campo] = request.form.get(campo, "")

        notas = []
        for numero in range(1, 4):
            nota = convertir_numero(valores[f"nota{numero}"])
            if not validar_rango(nota, NOTA_MINIMA, NOTA_MAXIMA):
                errores.append(
                    f"La Nota {numero} debe ser un número entre {NOTA_MINIMA} y {NOTA_MAXIMA}."
                )
            notas.append(nota)

        asistencia = convertir_numero(valores["asistencia"])
        if not validar_rango(asistencia, 0, 100):
            errores.append("La asistencia debe ser un número entre 0 y 100.")

        if not errores:
            promedio = calcular_promedio(notas)
            estado = determinar_estado(promedio, asistencia)
            agregar_al_historial(
                "Notas",
                f"Notas: {valores['nota1']}, {valores['nota2']}, {valores['nota3']} | "
                f"Asistencia: {valores['asistencia']}%",
                f"Promedio {promedio} - {estado}",
            )

    return render_template(
        "ejercicio1.html",
        valores=valores,
        errores=errores,
        promedio=promedio,
        estado=estado,
    )


@app.route("/ejercicio2", methods=["GET", "POST"])
def ejercicio2():
    """Formulario de nombres. Con POST busca el nombre con más letras."""
    valores = {"nombre1": "", "nombre2": "", "nombre3": ""}
    errores = []
    ganadores = None
    cantidad = None

    if request.method == "POST":
        for campo in valores:
            valores[campo] = request.form.get(campo, "").strip()

        nombres = list(valores.values())

        for numero, nombre in enumerate(nombres, start=1):
            if contar_letras(nombre) == 0:
                errores.append(f"El Nombre {numero} debe tener al menos una letra.")

        # El enunciado pide 3 nombres diferentes
        if not errores and len({nombre.lower() for nombre in nombres}) < 3:
            errores.append("Los tres nombres deben ser diferentes.")

        if not errores:
            ganadores, cantidad = buscar_nombres_mas_largos(nombres)
            agregar_al_historial(
                "Nombres",
                f"Nombres: {', '.join(nombres)}",
                f"{' y '.join(ganadores)} ({cantidad} caracteres)",
            )

    return render_template(
        "ejercicio2.html",
        valores=valores,
        errores=errores,
        ganadores=ganadores,
        cantidad=cantidad,
    )


@app.route("/historial")
def ver_historial():
    """Muestra todos los cálculos guardados en memoria."""
    # enumerate entrega la posición de cada registro, que se usa para borrarlo
    registros = list(enumerate(historial))
    return render_template("historial.html", registros=registros, filtro=None)


@app.route("/historial/<tipo>")
def filtrar_historial(tipo):
    """Ruta con parámetro en la URL: filtra el historial por ejercicio.
    Solo acepta 'notas' o 'nombres'; cualquier otro valor corta la conexión
    con un error 404."""
    if tipo not in ("notas", "nombres"):
        abort(404)
    filtrados = [
        (posicion, registro)
        for posicion, registro in enumerate(historial)
        if registro["ejercicio"].lower() == tipo
    ]
    return render_template("historial.html", registros=filtrados, filtro=tipo)


@app.route("/historial/borrar/<int:posicion>", methods=["POST"])
def borrar_registro(posicion):
    """Borra un registro del historial usando su posición en la lista."""
    if posicion < 0 or posicion >= len(historial):
        abort(404)
    historial.pop(posicion)
    return redirect(url_for("ver_historial"))


@app.route("/historial/borrar-todo", methods=["POST"])
def borrar_historial():
    """Vacía la lista completa y vuelve al historial."""
    historial.clear()
    return redirect(url_for("ver_historial"))


@app.errorhandler(404)
def pagina_no_encontrada(error):
    """Página propia para las rutas que no existen o que se abortan."""
    return render_template("404.html"), 404


if __name__ == "__main__":
    # debug=True muestra los errores con detalle mientras se desarrolla
    app.run(debug=True)
