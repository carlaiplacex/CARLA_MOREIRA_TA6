# Taller Semana 6 - Desarrollo web con Flask

Estudiante: Carla Moreira

Aplicación web hecha con Flask que tiene un menú principal con dos ejercicios:

- **Ejercicio 1:** recibe 3 notas (de 10 a 70) y la asistencia (de 0 a 100) y muestra el promedio y si la persona queda APROBADA o REPROBADA. Para aprobar, el promedio debe ser mayor o igual a 40 y la asistencia mayor o igual a 75%.
- **Ejercicio 2:** recibe 3 nombres diferentes y muestra el nombre con más letras y cuántas tiene. Si hay empate, muestra todos los nombres empatados.

También tiene una página de historial que guarda los cálculos en una lista en memoria. Se puede filtrar por ejercicio y borrar registros.

## Estructura

```
main.py               rutas y funciones de la aplicación
requirements.txt      dependencias (Flask)
templates/            páginas HTML (base.html y las que la extienden)
static/css/           hoja de estilos
```

## Cómo ejecutarla

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Luego abrir http://127.0.0.1:5000 en el navegador.
