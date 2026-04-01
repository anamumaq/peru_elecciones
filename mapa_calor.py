import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np

# Load and process data (same as in prueba_grafico_nuevo.py)
print("Loading data...")
df = pd.read_csv("Resultados_2da_vuelta_Version_PCM.csv", sep=';', encoding='latin1', index_col=False)

# RELLENAR NA POR 0
numeric_cols = ['N_ELEC_HABIL']
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors='coerce')
df[numeric_cols] = df[numeric_cols].fillna(0)

# Agregar N_ELEC_HABIL por departamento
df_dpto = (df
    .query('MESA_DE_VOTACION != "ANULADA"')
    .groupby('DEPARTAMENTO').agg({
        'N_ELEC_HABIL': 'sum'})
    .query('DEPARTAMENTO not in ["AFRICA","AMERICA","ASIA","EUROPA","OCEANIA"]')
    .assign(LOG_ELEC_HABIL = lambda x: np.log(x['N_ELEC_HABIL']))
    .reset_index()
)

df_provincia = (df
    .query('MESA_DE_VOTACION != "ANULADA"')
    .query('DEPARTAMENTO not in ["AFRICA","AMERICA","ASIA","EUROPA","OCEANIA"]')
    .groupby('PROVINCIA').agg({
        'N_ELEC_HABIL': 'sum'})
    .assign(LOG_ELEC_HABIL = lambda x: np.log(x['N_ELEC_HABIL']))
    .reset_index()
    .replace({'PROVINCIA': {
        'CA¿¿ETE':'CAÑETE',
        'NASCA':'NAZCA',
        #'PIURA':'PUIRA',
        #'VICTOR FAFARDO':'VICTOR FAJARDO',
        'MARA¿¿ON':'MARAÑON',
        'DATEM DEL MARA¿¿ON':'DATEM DEL MARAÑON',
        'FERRE¿¿AFE':'FERREÑAFE',
        'ANTONIO RAIMONDI':'ANTONIO RAYMONDI'}})
)
##print(df_provincia.query('PROVINCIA == "NASCA"'))
# Load GeoJSON files
print("Loading GeoJSON files...")
gpdpto = gpd.read_file("peru_departamental_simple.geojson")
gpprovincia = gpd.read_file("peru_provincial_simple.geojson")

# Check column names in GeoJSON
print("Departmental GeoJSON columns:", gpdpto.columns.tolist())
print("Provincial GeoJSON columns:", gpprovincia.columns.tolist())

# For departmental map, merge with df_dpto
# Assuming the department name column in GeoJSON is 'NOMBDEP'
gpdpto_merged = gpdpto.merge(df_dpto, left_on='NOMBDEP', right_on='DEPARTAMENTO', how='left')

# For provincial map, merge with df_provincia
# Assuming the province name column in GeoJSON is 'NOMBPROV'
gpprovincia_merged = gpprovincia.merge(df_provincia, left_on='NOMBPROV', right_on='PROVINCIA', how='left')

# Function to create and save heat map
def create_heat_map(gdf, value_column, title, filename, cmap='YlOrRd'):
    fig, ax = plt.subplots(1, 1, figsize=(15, 10))
    
    # Plot the map
    gdf.plot(column=value_column,
             cmap=cmap,
             linewidth=0.8,
             ax=ax,
             edgecolor='0.8',
             legend=True,
             missing_kwds={
                 "color": "lightgrey",
                 "edgecolor": "red",
                 "hatch": "///",
                 "label": "Missing values"})
    
    ax.set_title(title, fontsize=16)
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved {filename}")

# Create departmental heat map
create_heat_map(gpdpto_merged, 'LOG_ELEC_HABIL', 
                'Mapa de Calor Departamental - N_ELEC_HABIL', 
                'mapa_departamental_n_elec_habil.png')

# Create provincial heat map
create_heat_map(gpprovincia_merged, 'LOG_ELEC_HABIL', 
                'Mapa de Calor Provincial - N_ELEC_HABIL', 
                'mapa_provincial_n_elec_habil.png')

print("Maps generated successfully!")