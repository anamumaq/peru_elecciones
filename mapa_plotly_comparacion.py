import pandas as pd
import geopandas as gpd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import numpy as np

# Load and process data
print("Loading data...")
df = pd.read_csv("Resultados_2da_vuelta_Version_PCM.csv", sep=';', encoding='latin1', index_col=False)

# RELLENAR NA POR 0
numeric_cols = ['N_ELEC_HABIL', 'VOTOS_P1', 'VOTOS_P2']
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors='coerce')
df[numeric_cols] = df[numeric_cols].fillna(0)

# Filter out invalid rows
df = df.query('MESA_DE_VOTACION != "ANULADA"')
df = df.query('DEPARTAMENTO not in ["AFRICA","AMERICA","ASIA","EUROPA","OCEANIA"]')

# Agregar votos por departamento
df_dpto = (df
    .groupby('DEPARTAMENTO').agg({
        'VOTOS_P1': 'sum',
        'VOTOS_P2': 'sum',
        'N_ELEC_HABIL': 'sum'})
    .reset_index()
    .assign(
        diferencia_pct=lambda x: ((x['VOTOS_P1'] - x['VOTOS_P2']) / (x['VOTOS_P1'] + x['VOTOS_P2']) * 100).fillna(0),
        participacion_pct=lambda x: (x['VOTOS_P1'] + x['VOTOS_P2']) / x['N_ELEC_HABIL'] * 100,
        ganador=lambda x: np.where(x['VOTOS_P1'] > x['VOTOS_P2'], 'P1', 
                                  np.where(x['VOTOS_P2'] > x['VOTOS_P1'], 'P2', 'EMPATE'))
    )
)

# Agregar votos por provincia
df_provincia = (df
    .groupby('PROVINCIA').agg({
        'VOTOS_P1': 'sum',
        'VOTOS_P2': 'sum',
        'N_ELEC_HABIL': 'sum'})
    .reset_index()
    .replace({'PROVINCIA': {
        'CA¿¿ETE':'CAÑETE',
        'NASCA':'NAZCA',
        'MARA¿¿ON':'MARAÑON',
        'DATEM DEL MARA¿¿ON':'DATEM DEL MARAÑON',
        'FERRE¿¿AFE':'FERREÑAFE',
        'ANTONIO RAIMONDI':'ANTONIO RAYMONDI'}})
    .assign(
        diferencia_pct=lambda x: ((x['VOTOS_P1'] - x['VOTOS_P2']) / (x['VOTOS_P1'] + x['VOTOS_P2']) * 100).fillna(0),
        participacion_pct=lambda x: (x['VOTOS_P1'] + x['VOTOS_P2']) / x['N_ELEC_HABIL'] * 100,
        ganador=lambda x: np.where(x['VOTOS_P1'] > x['VOTOS_P2'], 'P1', 
                                  np.where(x['VOTOS_P2'] > x['VOTOS_P1'], 'P2', 'EMPATE'))
    )
)

# Load GeoJSON files
print("Loading GeoJSON files...")
#print(df_provincia.head())
gpdpto = gpd.read_file("peru_departamental_simple.geojson")
gpprovincia = gpd.read_file("peru_provincial_simple.geojson")

# Merge data with GeoJSON
gpdpto_merged = gpdpto.merge(df_dpto, left_on='NOMBDEP', right_on='DEPARTAMENTO', how='left')
gpprovincia_merged = gpprovincia.merge(df_provincia, left_on='NOMBPROV', right_on='PROVINCIA', how='left')

# Fill NaN values for merged columns
gpdpto_merged = gpdpto_merged.fillna({
    'VOTOS_P1': 0, 'VOTOS_P2': 0, 'N_ELEC_HABIL': 0,
    'diferencia_pct': 0, 'participacion_pct': 0, 'ganador': 'SIN DATOS'
})
gpprovincia_merged = gpprovincia_merged.fillna({
    'VOTOS_P1': 0, 'VOTOS_P2': 0, 'N_ELEC_HABIL': 0,
    'diferencia_pct': 0, 'participacion_pct': 0, 'ganador': 'SIN DATOS'
})

print(gpprovincia_merged.columns)

# Create custom data for tooltips
# gpdpto_merged['tooltip'] = gpdpto_merged.apply(lambda row: 
#     f"<b>{row['NOMBDEP']}</b><br>" +
#     f"Votos P1: {int(row['VOTOS_P1']):,}<br>" +
#     f"Votos P2: {int(row['VOTOS_P2']):,}<br>" +
#     f"Diferencia %: {row['diferencia_pct']:.2f}%<br>" +
#     f"Participación: {row['participacion_pct']:.2f}%", axis=1)

# gpprovincia_merged['tooltip'] = gpprovincia_merged.apply(lambda row: 
#     f"<b>{row['NOMBPROV']}</b><br>" +
#     f"Votos P1: {int(row['VOTOS_P1']):,}<br>" +
#     f"Votos P2: {int(row['VOTOS_P2']):,}<br>" +
#     f"Diferencia %: {row['diferencia_pct']:.2f}%<br>" +
#     f"Participación: {row['participacion_pct']:.2f}%", axis=1)

# Create subplot figure with 2 maps side by side
fig = make_subplots(
    rows=1, cols=2,
    subplot_titles=('Mapa Departamental - Ganador por Votos', 'Mapa Provincial - Ganador por Votos'),
    specs=[[{"type": "map"}, {"type": "map"}]]
)

# 1. Definimos el mapeo de categorías a números
ganador_to_num = {'SIN DATOS': 0, 'EMPATE': 1, 'P1': 2, 'P2': 3}

# 2. Creamos una escala de colores discreta personalizada
# Los valores van de 0 a 1, por lo que dividimos el rango según nuestras categorías
custom_colorscale = [
    [0.0, 'white'],     # 0: SIN DATOS
    [0.33, 'lightgray'], # 1: EMPATE
    [0.66, 'red'],       # 2: P1
    [1.0, 'blue']        # 3: P2
]

# --- BLOQUE DEPARTAMENTAL ---
fig.add_trace(
    go.Choroplethmap(
        geojson=gpdpto_merged.__geo_interface__,
        locations=gpdpto_merged['DEPARTAMENTO'],
        featureidkey="properties.DEPARTAMENTO",
        # Convertimos las etiquetas de texto a los números definidos arriba
        z=gpdpto_merged['ganador'].map(ganador_to_num), 
        colorscale=custom_colorscale,
        zmin=0,
        zmax=3,
        marker_opacity=0.7,
        marker_line_width=0.5,
        showscale=False,
        hoverinfo='location'
    ),
    row=1, col=1
)

# --- BLOQUE PROVINCIAL ---
fig.add_trace(
    go.Choroplethmap(
        geojson=gpprovincia_merged.__geo_interface__,
        locations=gpprovincia_merged['NOMBPROV'],
        featureidkey="properties.NOMBPROV",
        z=gpprovincia_merged['ganador'].map(ganador_to_num),
        colorscale=custom_colorscale,
        zmin=0,
        zmax=3,
        marker_opacity=0.7,
        marker_line_width=0.5,
        showscale=False,
        hoverinfo='location'
    ),
    row=1, col=2
)

# Update layout
fig.update_layout(
    map=dict(
        style="white-bg",
        zoom=4.2,
        center={"lat": -9.19, "lon": -75.02}
    ),
    # Configuración para el segundo mapa (col 2)
    map2=dict(
        style="white-bg",
        zoom=4.2,
        center={"lat": -9.19, "lon": -75.02}
    ),
    height=700,
    width=1200,
    margin={"r":0,"t":80,"l":0,"b":0},
    title_text="Comparación de Resultados Electorales por Departamento y Provincia",
    legend_title_text="Ganador",
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1,
        bgcolor="rgba(255,255,255,0.8)"
    )
)

# Save as HTML
fig.write_html("mapa_plotly_comparacion.html")
print("Mapa Plotly guardado como 'mapa_plotly_comparacion.html'")