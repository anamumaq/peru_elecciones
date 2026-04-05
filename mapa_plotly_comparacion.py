import pandas as pd
import geopandas as gpd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import numpy as np

# Carga y proceso
df = pd.read_csv("Resultados_2da_vuelta_Version_PCM.csv", sep=';', encoding='latin1', index_col=False)

# RELLENAR NA POR 0
numeric_cols = [
    'N_ELEC_HABIL',
    'VOTOS_P1',
    'VOTOS_P2',
    'VOTOS_VB',
    'VOTOS_VN',
    'VOTOS_VI',
    'N_CVAS'
]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors='coerce')
df[numeric_cols] = df[numeric_cols].fillna(0)

# Agregar votos por departamento
df_dpto = (df
    .query('MESA_DE_VOTACION != "ANULADA"')
    .query('DEPARTAMENTO not in ["AFRICA","AMERICA","ASIA","EUROPA","OCEANIA"]')
    .groupby('DEPARTAMENTO')
    .agg({
        'N_ELEC_HABIL': 'sum',
        'VOTOS_P1': 'sum',
        'VOTOS_P2': 'sum',
        'N_CVAS': 'sum',
        })
    .reset_index()
    .assign(
        prct_votos_1=lambda x: (x['VOTOS_P1'] / x['N_CVAS'] * 100),
        prct_votos_2=lambda x: (x['VOTOS_P2'] / x['N_CVAS'] * 100))
    .assign(
        ganador=lambda x: np.where(x['prct_votos_1'] > x['prct_votos_2'], 'P1', 
                                   np.where(x['prct_votos_2'] > x['prct_votos_1'], 'P2', 'EMPATE')),
        diff_prct_1=lambda x: x['prct_votos_1'] - x['prct_votos_2'],
        diff_prct_2=lambda x: x['prct_votos_2'] - x['prct_votos_1'],
        log_ELEC_HABIL=lambda x: np.log10(x['N_ELEC_HABIL'])
    )
)

# Agregar votos por provincia
df_provincia = (df
    .query('MESA_DE_VOTACION != "ANULADA"')
    .query('DEPARTAMENTO not in ["AFRICA","AMERICA","ASIA","EUROPA","OCEANIA"]')
    .groupby('PROVINCIA')
    .agg({
        'N_ELEC_HABIL': 'sum',
        'VOTOS_P1': 'sum',
        'VOTOS_P2': 'sum',
        'N_CVAS': 'sum',
        })
    .reset_index()
    .replace({'PROVINCIA': {
        'CA¿¿ETE':'CAÑETE',
        'NASCA':'NAZCA',
        'MARA¿¿ON':'MARAÑON',
        'DATEM DEL MARA¿¿ON':'DATEM DEL MARAÑON',
        'FERRE¿¿AFE':'FERREÑAFE',
        'ANTONIO RAIMONDI':'ANTONIO RAYMONDI'}})
    .assign(
        prct_votos_1=lambda x: (x['VOTOS_P1'] / x['N_CVAS'] * 100),
        prct_votos_2=lambda x: (x['VOTOS_P2'] / x['N_CVAS'] * 100))
    .assign(
        ganador=lambda x: np.where(x['prct_votos_1'] > x['prct_votos_2'], 'P1', 
                                   np.where(x['prct_votos_2'] > x['prct_votos_1'], 'P2', 'EMPATE')),
        diff_prct_1=lambda x: x['prct_votos_1'] - x['prct_votos_2'],
        diff_prct_2=lambda x: x['prct_votos_2'] - x['prct_votos_1'],
        log_ELEC_HABIL=lambda x: np.log10(x['N_ELEC_HABIL'])
    )
)

####################################
# Load GeoJSON files

gpdpto = gpd.read_file("peru_departamental_simple.geojson")
gpprovincia = gpd.read_file("peru_provincial_simple.geojson")
#####################################

# Merge data with GeoJSON
gpdpto_merged = gpdpto.merge(df_dpto, left_on='NOMBDEP', right_on='DEPARTAMENTO', how='left')
gpprovincia_merged = gpprovincia.merge(df_provincia, left_on='NOMBPROV', right_on='PROVINCIA', how='left')

#######################################
# # Fill NaN values for merged columns
# gpdpto_merged = gpdpto_merged.fillna({
#     'VOTOS_P1': 0, 'VOTOS_P2': 0, 'N_ELEC_HABIL': 0,
#     'diferencia_pct': 0, 'participacion_pct': 0, 'ganador': 'SIN DATOS'
# })
# gpprovincia_merged = gpprovincia_merged.fillna({
#     'VOTOS_P1': 0, 'VOTOS_P2': 0, 'N_ELEC_HABIL': 0,
#     'diferencia_pct': 0, 'participacion_pct': 0, 'ganador': 'SIN DATOS'
# })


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

# CREACION DE GRAFICOS

# Definimos el mapeo de categorías a números
ganador_to_num = {'SIN DATOS': 0, 'EMPATE': 1, 'P1': 2, 'P2': 3}
# 2. Creamos una escala de colores discreta personalizada
# Los valores van de 0 a 1, por lo que dividimos el rango según nuestras categorías
custom_colorscale = [
    [0.0, 'white'],     # 0: SIN DATOS
    [0.33, 'lightgray'], # 1: EMPATE
    [0.66, 'red'],       # 2: P1
    [1.0, 'Orange']        # 3: P2
]

# --- BLOQUE DEPARTAMENTAL ---
fig_dpto = make_subplots(
    rows=1, cols=3,
    subplot_titles=(
        'Puesto v1 vs puesto 2 por Departamento', 
        'Difrencia porcentual por Departamento', 
        'Correlación: Diferencia porcentual vs Electores Hábiles (log)'
    ),
    specs=[[{"type": "map"}, {"type": "map"}, {"type": "xy"}]]
)

fig_dpto.add_trace(
    go.Choroplethmap(
        geojson=gpdpto_merged.__geo_interface__,
        locations=gpdpto_merged['DEPARTAMENTO'],
        featureidkey="properties.DEPARTAMENTO",
        z=gpdpto_merged['ganador'].map(ganador_to_num), 
        colorscale=custom_colorscale,
        zmin=0,
        zmax=3,
        marker_opacity=0.8,
        marker_line_width=0.2,
        showscale=False,
        hoverinfo='location'
    ),
    row=1, col=1
)

fig_dpto.add_trace(
    go.Choroplethmap(
        geojson=gpdpto_merged.__geo_interface__,
        locations=gpdpto_merged['DEPARTAMENTO'],
        featureidkey="properties.DEPARTAMENTO",
        z=gpdpto_merged['diff_prct_1'], 
        colorscale='Reds', 
        zmin=gpdpto_merged['diff_prct_1'].min(),
        zmax=gpdpto_merged['diff_prct_1'].max(), 
        marker_opacity=0.8,
        marker_line_width=0.2,
        showscale=True,
        hovertemplate="<b>%{location}</b><br>Diferencia: %{z:.2f}%<extra></extra>"
    ),
    row=1, col=2
)

fig_dpto.add_trace(
    go.Scatter(
        x=gpdpto_merged['diff_prct_1'],
        y=gpdpto_merged['log_ELEC_HABIL'],
        mode='markers',
        text=gpdpto_merged['DEPARTAMENTO'], # Nombre del depto al pasar el mouse
        marker=dict(
            size=12,
            color=gpdpto_merged['diff_prct_1'],
            colorscale='Reds', # Mismo estilo que tu heatmap para consistencia
            showscale=False,
            line=dict(width=1, color='Black'),
            opacity=0.7
        ),
        hovertemplate=(
            "<b>%{text}</b><br>" +
            "Electores: %{x:,.0f}<br>" +
            "Diferencia: %{y:.2f}%<extra></extra>"
        )
    ),
    row=1, col=3
)

m, b = np.polyfit(gpdpto_merged['diff_prct_1'], gpdpto_merged['log_ELEC_HABIL'], 1)

# 3. Crear los puntos de la línea (inicio y fin)
x_line = np.linspace(gpdpto_merged['diff_prct_1'].min(), gpdpto_merged['diff_prct_1'].max(), 100)
y_line = m * x_line + b

r_squared = (np.corrcoef(gpdpto_merged['diff_prct_1'], gpdpto_merged['log_ELEC_HABIL'])[0,1])**2

fig_dpto.add_trace(
    go.Scatter(
        x=x_line, 
        y=y_line, 
        mode='lines', 
        name=f'Ajuste: y={m:.2f}x + {b:.2f} (R²={r_squared:.2f})',
        line=dict(color='darkred', dash='dash', width=2)
    ),
    row=1, col=3
)

fig_dpto.update_layout(
    height=600,
    showlegend=False,
    map=dict(style="white-bg", center={"lat": -9.19, "lon": -75.02}, zoom=4),
    map2=dict(style="white-bg", center={"lat": -9.19, "lon": -75.02}, zoom=4),
    template='simple_white',
    xaxis3=dict(
        title="Electores Hábiles (log)",
        type="log", # Aplicamos escala logarítmica como dice tu título
        gridcolor='lightgrey'
    ),
    yaxis3=dict(
        title="Diferencia Porcentual",
        gridcolor='lightgrey'
    ),
    margin=dict(l=20, r=20, t=50, b=20)
)

# # Configuración de los ejes para el gráfico de dispersión
fig_dpto.update_yaxes(title_text="Log Electores Hábiles", row=1, col=3)
fig_dpto.update_xaxes(title_text="Dif. Votos (%)", row=1, col=3)

fig_dpto.show()

# CREACION DE GRAFICOS
# --- BLOQUE PROVINCIAL ---
fig_prov = make_subplots(
    rows=1, cols=3,
    subplot_titles=(
        'Puesto v1 vs puesto 2 por Provincia', 
        'Difrencia porcentual por Provincia', 
        'Correlación: Diferencia porcentual vs Electores Hábiles (log)'
    ),
    specs=[[{"type": "map"}, {"type": "map"}, {"type": "xy"}]]
)

fig_prov.add_trace(
    go.Choroplethmap(
        geojson=gpprovincia_merged.__geo_interface__,
        locations=gpprovincia_merged['NOMBPROV'],
        featureidkey="properties.NOMBPROV",
        z=gpprovincia_merged['ganador'].map(ganador_to_num),
        colorscale=custom_colorscale,
        zmin=0,
        zmax=3,
        marker_opacity=0.7,
        marker_line_width=0.2,
        showscale=False,
        hoverinfo='location'
    ),
    row=1, col=1
)

# # Update layout
fig_prov.add_trace(
    go.Choroplethmap(
        geojson=gpprovincia_merged.__geo_interface__,
        locations=gpprovincia_merged['NOMBPROV'],
        featureidkey="properties.NOMBPROV",
        z=gpprovincia_merged['diff_prct_1'], 
        colorscale='Reds',
        zmin=gpprovincia_merged['diff_prct_1'].min(),
        zmax=gpprovincia_merged['diff_prct_1'].max(),
        marker_opacity=0.8,
        marker_line_width=0.5,
        showscale=True, 
        hovertemplate="<b>%{location}</b><br>Diferencia: %{z:.2f}%<extra></extra>"
    ),
    row=1, col=2
)

fig_prov.add_trace(
    go.Scatter(
        x=gpprovincia_merged['prct_votos_1'],
        y=gpprovincia_merged['log_ELEC_HABIL'],
        mode='markers',
        text=gpprovincia_merged['NOMBPROV'], # Nombre del provincia al pasar el mouse
        marker=dict(
            size=12,
            color=gpprovincia_merged['diff_prct_1'],
            colorscale='Reds', # Mismo estilo que tu heatmap para consistencia
            showscale=False,
            line=dict(width=1, color='Black'),
            opacity=0.7
        ),
        hovertemplate=(
            "<b>%{text}</b><br>" +
            "Electores: %{x:,.0f}<br>" +
            "Diferencia: %{y:.2f}%<extra></extra>"
        )
    ),
    row=1, col=3
)

m, b = np.polyfit(gpprovincia_merged['prct_votos_1'], gpprovincia_merged['log_ELEC_HABIL'], 1)

# 3. Crear los puntos de la línea (inicio y fin)
x_line = np.linspace(gpprovincia_merged['prct_votos_1'].min(), gpprovincia_merged['prct_votos_1'].max(), 100)
y_line = m * x_line + b

r_squared = (np.corrcoef(gpprovincia_merged['prct_votos_1'], gpprovincia_merged['log_ELEC_HABIL'])[0,1])**2

fig_prov.add_trace(
    go.Scatter(
        x=x_line, 
        y=y_line, 
        mode='lines', 
        name=f'Ajuste: y={m:.2f}x + {b:.2f} (R²={r_squared:.2f})',
        line=dict(color='darkred', dash='dash', width=2)
    ),
    row=1, col=3
)

fig_prov.update_yaxes(title_text="Log Electores Hábiles", row=1, col=3)
fig_prov.update_xaxes(title_text="Votos (%)", row=1, col=3)

fig_prov.update_layout(
    height=600,
    showlegend=False,
    map=dict(style="white-bg", center={"lat": -9.19, "lon": -75.02}, zoom=4),
    map2=dict(style="white-bg", center={"lat": -9.19, "lon": -75.02}, zoom=4),
    template='simple_white',
    xaxis3=dict(
        title="Electores Hábiles (log)",
        type="log", # Aplicamos escala logarítmica como dice tu título
        gridcolor='lightgrey'
    ),
    yaxis3=dict(
        title="Diferencia Porcentual",
        gridcolor='lightgrey'
    ),
    margin=dict(l=20, r=20, t=50, b=20)
)

fig_prov.show()
