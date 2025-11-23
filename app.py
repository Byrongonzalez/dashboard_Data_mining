# app.py
from flask import Flask, render_template, request, send_file, redirect, url_for, flash
import pandas as pd
import plotly.express as px
import plotly.io as pio
import os
import traceback

from limpieza import limpiar_dataset   # Tu limpieza.py (debe contener limpiar_dataset)

app = Flask(__name__)
app.secret_key = "cambialo_por_una_llave_segura"

# Carpeta de uploads y salida
UPLOAD_FOLDER = "uploads"
OUTPUT_DATA = "dataset_limpio.xlsx"
GRAPH_FOLDER = "static/graficos_html"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(GRAPH_FOLDER, exist_ok=True)


# Path de demo (archivo que subiste anteriormente)
# Nota: este archivo está en tu entorno si lo subiste: /mnt/data/datos_campaña.xlsx
DEMO_SAMPLE_PATH = "/mnt/data/datos_campaña.xlsx"


# ---------------------------
# Funciones utilitarias
# ---------------------------
def guardar_grafico(fig, filename):
    """Guarda figura Plotly como archivo HTML en GRAPH_FOLDER y retorna la ruta relativa."""
    filepath = os.path.join(GRAPH_FOLDER, filename)
    pio.write_html(fig, file=filepath, auto_open=False, include_plotlyjs="cdn")
    return filepath


def aplicar_estilo_figura(fig, valores):
    """Aplica texto sobre las barras y hovertemplate; ignora si valores vacíos."""
    try:
        fig.update_traces(text=valores, textposition="outside", hovertemplate="%{x}: %{y}")
    except Exception:
        # tolerancia: si no aplica (por ejemplo gráfico no tiene esa forma), se ignora
        pass
    fig.update_layout(showlegend=False, margin=dict(t=40, b=40, l=20, r=20))
    return fig


def safe_value_counts_series(series):
    """Retorna una serie con value_counts o None si columna no existe / vacía."""
    if series is None:
        return None
    try:
        vc = series.value_counts()
        if vc.sum() == 0:
            return None
        return vc
    except Exception:
        return None


# ---------------------------
# Rutas
# ---------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/demo")
def demo():
    """
    Procesa el archivo de muestra (si existe) en /mnt/data/datos_campaña.xlsx
    útil para pruebas sin subir archivo.
    """
    if not os.path.exists(DEMO_SAMPLE_PATH):
        flash("No se encontró el archivo de demostración en: " + DEMO_SAMPLE_PATH, "warning")
        return redirect(url_for("index"))

    return redirect(url_for("procesar_demo"))


@app.route("/procesar_demo")
def procesar_demo():
    """Procesa el archivo demo y muestra el dashboard (usa same logic que /procesar)."""
    try:
        df = limpiar_dataset(DEMO_SAMPLE_PATH)
        # Guardar dataset limpio
        df.to_excel(OUTPUT_DATA, index=False)
        graficos = generar_graficos_desde_df(df)
        descripciones = obtener_descripciones()
        return render_template("index.html", procesado=True, graficos=graficos, descripciones=descripciones)
    except Exception as e:
        traceback.print_exc()
        flash("Error procesando demo: " + str(e), "danger")
        return redirect(url_for("index"))


@app.route("/procesar", methods=["POST"])
def procesar():
    """Recibe un archivo subido por el usuario, lo limpia y genera gráficos."""
    try:
        if "archivo" not in request.files:
            flash("No se envió ningún archivo.", "warning")
            return redirect(url_for("index"))

        file = request.files["archivo"]
        if file.filename == "":
            flash("No se seleccionó un archivo.", "warning")
            return redirect(url_for("index"))

        # Guardar archivo subido temporalmente
        filename = file.filename
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)

        # LIMPIEZA (usa tu limpieza.py)
        df = limpiar_dataset(filepath)

        # Guardar dataset limpio para descargar
        df.to_excel(OUTPUT_DATA, index=False)

        # Generar gráficos
        graficos = generar_graficos_desde_df(df)
        descripciones = obtener_descripciones()

        return render_template("index.html", procesado=True, graficos=graficos, descripciones=descripciones)

    except Exception as e:
        traceback.print_exc()
        flash("Error procesando archivo: " + str(e), "danger")
        return redirect(url_for("index"))


@app.route("/descargar")
def descargar():
    """Descarga el dataset limpio generado."""
    if not os.path.exists(OUTPUT_DATA):
        flash("Aún no se ha generado el dataset limpio. Procesa un archivo primero.", "warning")
        return redirect(url_for("index"))
    return send_file(OUTPUT_DATA, as_attachment=True)


# ---------------------------
# Generación de gráficos
# ---------------------------
def generar_graficos_desde_df(df):
    """
    Genera todos los gráficos deseados a partir del DataFrame limpio.
    Retorna un dict {nombre: ruta_relativa_html}.
    """
    graficos = {}

    # Helper: crear df de value_counts renombrado
    def vc_df(series, col_name_x="X", col_name_y="Cantidad"):
        vc = safe_value_counts_series(series)
        if vc is None:
            return None
        tmp = vc.reset_index()
        tmp.columns = [col_name_x, col_name_y]
        return tmp

    # 1) Leads por Asesor (si existe columna)
    if "Asesor" in df.columns:
        df_asesor = vc_df(df["Asesor"], col_name_x="Asesor", col_name_y="Cantidad")
        if df_asesor is not None:
            fig = px.bar(df_asesor, x="Asesor", y="Cantidad", title="Leads por Asesor")
            aplicar_estilo_figura(fig, df_asesor["Cantidad"].values)
            graficos["asesor"] = guardar_grafico(fig, "asesor.html")

    # 2) Países / Ciudades / Cantones / Parroquias (por nivel_geografico)
    if "nivel_geografico" in df.columns and "ubicacion_normalizada" in df.columns:
        for nivel, key in [("PAIS", "paises"), ("CIUDAD", "ciudades"), ("CANTON", "cantones"), ("PARROQUIA", "parroquias")]:
            sub = df[df["nivel_geografico"] == nivel]["ubicacion_normalizada"]
            tmp = vc_df(sub, col_name_x="Ubicacion", col_name_y="Cantidad")
            if tmp is not None:
                title_map = {
                    "PAIS": "Distribución por País",
                    "CIUDAD": "Distribución por Ciudad",
                    "CANTON": "Distribución por Cantón",
                    "PARROQUIA": "Distribución por Parroquia"
                }
                fig = px.bar(tmp, x="Ubicacion", y="Cantidad", title=title_map[nivel])
                aplicar_estilo_figura(fig, tmp["Cantidad"].values)
                graficos[key] = guardar_grafico(fig, f"{key}.html")

    # 3) Medio de contacto
    if "Medio de contacto" in df.columns:
        tmp = vc_df(df["Medio de contacto"], col_name_x="Medio", col_name_y="Cantidad")
        if tmp is not None:
            fig = px.bar(tmp, x="Medio", y="Cantidad", title="Medio de Contacto")
            aplicar_estilo_figura(fig, tmp["Cantidad"].values)
            graficos["medio"] = guardar_grafico(fig, "medio.html")

    # 4) Género
    if "GENERO" in df.columns:
        tmp = vc_df(df["GENERO"], col_name_x="Genero", col_name_y="Cantidad")
        if tmp is not None:
            fig = px.bar(tmp, x="Genero", y="Cantidad", title="Distribución por Género")
            aplicar_estilo_figura(fig, tmp["Cantidad"].values)
            graficos["genero"] = guardar_grafico(fig, "genero.html")

    # 5) Mes
    if "mes_nombre" in df.columns:
        tmp = vc_df(df["mes_nombre"], col_name_x="Mes", col_name_y="Cantidad")
        if tmp is not None:
            # Ordenar por meses si se desea (opcional). Aquí dejamos por frecuencia.
            fig = px.bar(tmp, x="Mes", y="Cantidad", title="Clientes por Mes")
            aplicar_estilo_figura(fig, tmp["Cantidad"].values)
            graficos["mes"] = guardar_grafico(fig, "mes.html")

    # 6) Día de la semana
    if "dia_semana" in df.columns:
        tmp = vc_df(df["dia_semana"], col_name_x="Dia", col_name_y="Cantidad")
        if tmp is not None:
            # Opcional: ordenar días de la semana (Lunes..Domingo)
            order = ["Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo"]
            # Asegurar que si existen esos días se mantenga el orden
            if set(tmp["Dia"]).issuperset(order):
                tmp["Dia"] = pd.Categorical(tmp["Dia"], categories=order, ordered=True)
                tmp = tmp.sort_values("Dia")
            fig = px.bar(tmp, x="Dia", y="Cantidad", title="Clientes por Día de Semana")
            aplicar_estilo_figura(fig, tmp["Cantidad"].values)
            graficos["dia"] = guardar_grafico(fig, "dia.html")

    # 7) Hora
    if "hora" in df.columns:
        # filtramos desconocidos
        try:
            horas = pd.to_numeric(df[df["hora"] != "desconocido"]["hora"], errors="coerce").dropna().astype(int)
            tmp = vc_df(horas, col_name_x="Hora", col_name_y="Cantidad")
            if tmp is not None:
                # Aseguramos tener todas las horas 0..23 para mostrar
                all_hours = pd.DataFrame({"Hora": range(24)})
                tmp = all_hours.merge(tmp, on="Hora", how="left").fillna(0)
                tmp["Cantidad"] = tmp["Cantidad"].astype(int)
                fig = px.bar(tmp, x="Hora", y="Cantidad", title="Clientes por Hora del Día")
                aplicar_estilo_figura(fig, tmp["Cantidad"].values)
                graficos["hora"] = guardar_grafico(fig, "hora.html")
        except Exception:
            pass

    return graficos


def obtener_descripciones():
    """Diccionario de descripciones para cada gráfico (se pasa a template)."""
    return {
        "asesor": "Distribución de los leads captados por cada asesor.",
        "paises": "Países desde donde se registraron los usuarios.",
        "ciudades": "Ciudades principales registradas en la campaña.",
        "cantones": "Distribución por cantones detectados.",
        "parroquias": "Distribución por parroquias asociadas a los registros.",
        "medio": "Medios por los cuales los usuarios llegaron a la campaña.",
        "genero": "Análisis de género inferido de los registros.",
        "mes": "Cantidad de registros por mes del año.",
        "dia": "Días de la semana con mayor actividad.",
        "hora": "Horas del día donde se generaron más registros."
    }


# ---------------------------
# Run
# ---------------------------
if __name__ == "__main__":
    # ejecutar app
    app.run(debug=True, port=5000)
