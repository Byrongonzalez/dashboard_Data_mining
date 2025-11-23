import pandas as pd
import plotly.express as px
from dash import Dash, html, dcc

# Dataset ya limpio lo cargamos para el Dashboard
df = pd.read_excel("datos_campaña_limpios.xlsx")

# 1. Leads por asesor
leads_asesor = df["Asesor"].value_counts().reset_index()
leads_asesor.columns = ["Asesor", "Cantidad"]
asesor_top = leads_asesor.loc[leads_asesor["Cantidad"].idxmax(), "Asesor"]
cantidad_top = leads_asesor["Cantidad"].max()
# 2. PREPARACIÓN DE DATOS GEOGRÁFICOS
# Crear DataFrames separados por nivel geográfico
def preparar_datos_geograficos(df):
    # Filtrar datos por nivel geográfico
    paises = df[df['nivel_geografico'].isin(['PAIS', 'DESCONOCIDO'])]['ubicacion_normalizada'].value_counts().reset_index()
    paises.columns = ['Ubicación', 'Cantidad']
    paises_top = paises.loc[paises["Cantidad"].idxmax(), "Ubicación"]
    cantidadPais_top = paises["Cantidad"].max()
    ciudades = df[df['nivel_geografico'].isin(['CIUDAD', 'DESCONOCIDO'])]['ubicacion_normalizada'].value_counts().reset_index()
    ciudades.columns = ['Ubicación', 'Cantidad']
    ciudades_top = ciudades.loc[ciudades["Cantidad"].idxmax(), "Ubicación"]
    cantidadCiudad_top = ciudades["Cantidad"].max()
    cantones = df[df['nivel_geografico'].isin(['CANTON', 'DESCONOCIDO'])]['ubicacion_normalizada'].value_counts().reset_index()
    cantones.columns = ['Ubicación', 'Cantidad']
    canton_top = cantones.loc[cantones["Cantidad"].idxmax(), "Ubicación"]
    cantidadCanton_top = cantones["Cantidad"].max()
    parroquias = df[df['nivel_geografico'].isin(['PARROQUIA', 'DESCONOCIDO'])]['ubicacion_normalizada'].value_counts().reset_index()
    parroquias.columns = ['Ubicación', 'Cantidad']
    parroquia_top = parroquias.loc[parroquias["Cantidad"].idxmax(), "Ubicación"]
    cantidadParroquia_top = parroquias["Cantidad"].max()
    return paises, paises_top, cantidadPais_top, ciudades,ciudades_top,cantidadCiudad_top, cantones,cantidadCanton_top,canton_top,parroquia_top,cantidadParroquia_top, parroquias

paises_df, paises_top, cantidadPais_top, ciudades_df,ciudad_top, cantidadCiudad_top, cantones_df,cantidadCanton_top,canton_top,parroquia_top,cantidadParroquia_top, parroquias_df = preparar_datos_geograficos(df)


# 3. Medio donde llegó el lead
medio_contacto = df["Medio de contacto"].value_counts().reset_index()
medio_contacto.columns = ["Medio", "Cantidad"]
medio_top = medio_contacto.loc[medio_contacto["Cantidad"].idxmax(), "Medio"]
medio_cantidad= medio_contacto["Cantidad"].max()
# 4. Genero
tendencia_genero = df['GENERO'].value_counts().reset_index()
tendencia_genero.columns = ["Género","Cantidad"]
genero_top = tendencia_genero.loc[tendencia_genero["Cantidad"].idxmax(), "Género"]
cantidad_genero_top = tendencia_genero["Cantidad"].max()
# 5. Tendencias temporales por mes
tendencia_mes = df["mes_nombre"].value_counts().reset_index()
tendencia_mes.columns = ["Mes", "Cantidad"]
mes_top = tendencia_mes.loc[tendencia_mes["Cantidad"].idxmax(), "Mes"]
cantidad_mes_top = tendencia_mes["Cantidad"].max()
# 6. Leads por día de semana
tendencia_dia = df["dia_semana"].value_counts().reset_index()
tendencia_dia.columns = ["Día", "Cantidad"]
dia_top = tendencia_dia.loc[tendencia_dia["Cantidad"].idxmax(), "Día"]
cantidad_dia_top = tendencia_dia["Cantidad"].max()

# 7. Leads por hora de semana
def hora_am_pm(h):
    if h == 0:
        return "12 AM"
    elif 1 <= h < 12:
        return f"{h} AM"
    elif h == 12:
        return "12 PM"
    else:
        return f"{h-12} PM"


tendencia_hora = df[df["hora"] != "desconocido"]["hora"].astype(int)
tendencia_hora = tendencia_hora.value_counts().reset_index()
tendencia_hora.columns = ["Hora", "Cantidad"]
# Crear rango completo de horas
rango_horas = pd.DataFrame({"Hora": range(24)})
# Asegurar que tendencia_hora tenga todas las horas de 0 a 23
tendencia_hora = rango_horas.merge(tendencia_hora, on="Hora", how="left")
# Rellenar las horas sin datos con cero
tendencia_hora["Cantidad"] = tendencia_hora["Cantidad"].fillna(0).astype(int)
hora_top = tendencia_hora.loc[tendencia_hora["Cantidad"].idxmax(), "Hora"]
# Obtener el valor máximo
cantidad_hora_top = tendencia_hora["Cantidad"].max()
# Filtrar todas las horas con esa cantidad
horas_top = tendencia_hora[tendencia_hora["Cantidad"] == cantidad_hora_top]["Hora"].tolist()
# Convertir a formato AM/PM
horas_top_am_pm = ", ".join([hora_am_pm(h) for h in horas_top])


fig_leads_asesor = px.bar(
    leads_asesor,
    x="Asesor",
    y="Cantidad",
    title="Cliente Por Asesor",
    text="Cantidad"
)
fig_leads_asesor.update_traces(texttemplate='%{text}', textposition='auto')

fig_leads_asesor.add_annotation(
    text=f"La persona con mayor cantidad de clientes atendidos es: {asesor_top} ({cantidad_top} clientes).",
    xref="paper", yref="paper",
    x=0.5, y=-0.25,
    showarrow=False,
    font=dict(size=13, color="black")
)


fig_medio_contacto=px.bar(
        medio_contacto,
        x="Medio",
        y="Cantidad",
        title="Histograma: Medio de contacto hacia el Cliente",
        text="Cantidad"
)
fig_medio_contacto.update_traces(texttemplate='%{text}', textposition='auto')

fig_medio_contacto.add_annotation(
    text=f"El medio de contacto más utilizado es: {medio_top} ({medio_cantidad}).",
    xref="paper", yref="paper",
    x=0.5, y=-0.25,
    showarrow=False,
    font=dict(size=13, color="black")
)


fig_genero=px.bar(
        tendencia_genero,
        x="Género",
        y="Cantidad",
        title="Tendencia en el Género de los clientes",
        text="Cantidad"
)
fig_genero.update_traces(texttemplate='%{text}', textposition='auto')

fig_genero.add_annotation(
    text=f"El género con mayor presencia es: {genero_top} ({cantidad_genero_top}).",
    xref="paper", yref="paper",
    x=0.5, y=-0.25,
    showarrow=False,
    font=dict(size=13, color="black")
)

fig_tendencia_mes=px.bar(
        tendencia_mes,
        x="Mes",
        y="Cantidad",
        title="Tendencia Temporal: Clientes por Mes",
        text="Cantidad"
)
fig_tendencia_mes.update_traces(texttemplate='%{text}', textposition='auto')

fig_tendencia_mes.add_annotation(
    text=f"El mes con mayor número de clientes es: {mes_top} ({cantidad_mes_top}).",
    xref="paper", yref="paper",
    x=0.5, y=-0.25,
    showarrow=False,
    font=dict(size=13, color="black")
)
fig_tendencia_dia=px.bar(
        tendencia_dia,
        x="Día",
        y="Cantidad",
        title="Tendencia Temporal: Clientes por Día",
        text="Cantidad"
)
fig_tendencia_dia.update_traces(texttemplate='%{text}', textposition='auto')

fig_tendencia_dia.add_annotation(
    text=f"El día con más clientes es: {dia_top} ({cantidad_dia_top}).",
    xref="paper", yref="paper",
    x=0.5, y=-0.25,
    showarrow=False,
    font=dict(size=13, color="black")
)

fig_tendencia_hora = px.bar(
    tendencia_hora,
    x="Hora",
    y="Cantidad",
    title="Tendencia Temporal: Hora frecuente de clientes por Día",
    text="Cantidad"
)

fig_tendencia_hora.update_traces(texttemplate='%{text}', textposition='outside')

# Mostrar todas las horas de 0 a 23
fig_tendencia_hora.update_layout(
    xaxis=dict(
        tickmode="array",
        tickvals=list(range(24)),
        ticktext=[str(h) for h in range(24)]
    )
)

fig_tendencia_hora.add_annotation(
    text=f"Las horas con más clientes son: {horas_top_am_pm} ({cantidad_hora_top} clientes).",
    xref="paper", yref="paper",
    x=0.5, y=-0.25,
    showarrow=False,
    font=dict(size=13, color="black")
)


# Crear figuras geográficas con colores diferentes para cada nivel
# Configuración de colores por nivel geográfico
color_pais = '#FF6B6B'      # Rojo
color_ciudad = '#4ECDC4'    # Turquesa
color_canton = '#45B7D1'    # Azul
color_parroquia = '#96CEB4' # Verde

fig_paises = px.bar(
    paises_df,
    x="Ubicación",
    y="Cantidad",
    title="Distribución de Clientes por País",
    color_discrete_sequence=[color_pais],
    text="Cantidad"
)

fig_paises.add_annotation(
    text=f"El Pais con mayor cantidad de clientes es: {paises_top} ({cantidadPais_top} clientes).",
    xref="paper", yref="paper",
    x=0.5, y=-0.25,
    showarrow=False,
    font=dict(size=13, color="black")
)
fig_ciudades = px.bar(
    ciudades_df,
    x="Ubicación",
    y="Cantidad",
    title="Distribución de Clientes por Ciudad",
    color_discrete_sequence=[color_ciudad],
    text="Cantidad"
)

fig_ciudades.add_annotation(
    text=f"La ciudad con mayor cantidad de clientes es: {ciudad_top} ({cantidadCiudad_top} clientes).",
    xref="paper", yref="paper",
    x=0.5, y=-0.40,
    showarrow=False,
    font=dict(size=13, color="black")
)
fig_cantones = px.bar(
    cantones_df,
    x="Ubicación",
    y="Cantidad",
    title="Distribución de Clientes por Cantón",
    color_discrete_sequence=[color_canton],
    text="Cantidad"
)

fig_cantones.add_annotation(
    text=f"El cantón con mayor cantidad de clientes es: {canton_top} ({cantidadCanton_top} clientes).",
    xref="paper", yref="paper",
    x=0.5, y=-0.42,
    showarrow=False,
    font=dict(size=13, color="black")
)
fig_parroquias = px.bar(
    parroquias_df,
    x="Ubicación",
    y="Cantidad",
    title="Distribución de Clientes por Parroquia",
    color_discrete_sequence=[color_parroquia],
    text="Cantidad"
)
fig_parroquias.add_annotation(
    text=f"La parroquia con mayor cantidad de clientes es: {parroquia_top} ({cantidadParroquia_top} clientes).",
    xref="paper", yref="paper",
    x=0.5, y=-0.30,
    showarrow=False,
    font=dict(size=13, color="black")
)




# Crear app Dash normal
app = Dash(__name__)
# Layout
app.layout = html.Div([
    html.H1("Dashboard de Datos ", style={"textAlign": "center",
            "color": "white"}),  
# Gráfico: Leads por asesor
dcc.Graph(id="grafico_leads_asesor", figure=fig_leads_asesor),
# Sección de Distribución Geográfica
dcc.Graph(id="grafico_paises", figure=fig_paises),
dcc.Graph(id="grafico_ciudades", figure=fig_ciudades),
dcc.Graph(id="grafico_cantones", figure=fig_cantones),
dcc.Graph(id="grafico_parroquias", figure=fig_parroquias),      
# Gráfico: Medio de contacto cliente
dcc.Graph(id="grafico_medio_contacto", figure=fig_medio_contacto),
# Tendencia genero
dcc.Graph(id="grafico_genero", figure=fig_genero),
# Tendencia temporal por mes
dcc.Graph(id="grafico_tendencia_mes", figure=fig_tendencia_mes),
# Leads por día de la semana
dcc.Graph(id="grafico_tendencia_dia", figure=fig_tendencia_dia),
# Leads por hora del dia
dcc.Graph(id="grafico_tendencia_hora", figure=fig_tendencia_hora),
])

# Para ejecutar como script
if __name__ == "__main__":
    app.run(debug=True)
