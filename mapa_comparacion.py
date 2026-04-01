import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np

# Load and process data
print("Loading data...")
df = pd.read_csv("Resultados_2da_vuelta_Version_PCM.csv", sep=';', encoding='latin1', index_col=False)

# RELLENAR NA POR 0
numeric_cols = ['N_ELEC_HABIL', 'VOTOS_P1', 'VOTOS_P2']
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors='coerce')
df[numeric_cols] = df[numeric_cols].fillna(0)

# Agregar votos por departamento
df_dpto = (df
    .query('MESA_DE_VOTACION != "ANULADA"')
    .query('DEPARTAMENTO not in ["AFRICA","AMERICA","ASIA","EUROPA","OCEANIA"]')
    .groupby('DEPARTAMENTO').agg({
        'VOTOS_P1': 'sum',
        'VOTOS_P2': 'sum'})
    .reset_index()
    .assign(ganador = lambda x: np.where(x['VOTOS_P1'] > x['VOTOS_P2'], 'P1', 
                                np.where(x['VOTOS_P2'] > x['VOTOS_P1'], 'P2', 'EMPATE')))
)

# Agregar votos por provincia
df_provincia = (df
    .query('MESA_DE_VOTACION != "ANULADA"')
    .query('DEPARTAMENTO not in ["AFRICA","AMERICA","ASIA","EUROPA","OCEANIA"]')
    .groupby('PROVINCIA').agg({
        'VOTOS_P1': 'sum',
        'VOTOS_P2': 'sum'})
    .reset_index()
    .replace({'PROVINCIA': {
        'CA¿¿ETE':'CAÑETE',
        'NASCA':'NAZCA',
        'MARA¿¿ON':'MARAÑON',
        'DATEM DEL MARA¿¿ON':'DATEM DEL MARAÑON',
        'FERRE¿¿AFE':'FERREÑAFE',
        'ANTONIO RAIMONDI':'ANTONIO RAYMONDI'}})
    .assign(ganador = lambda x: np.where(x['VOTOS_P1'] > x['VOTOS_P2'], 'P1', 
                                np.where(x['VOTOS_P2'] > x['VOTOS_P1'], 'P2', 'EMPATE')))
)


# Load GeoJSON files
print("Loading GeoJSON files...")
gpdpto = gpd.read_file("peru_departamental_simple.geojson")
gpprovincia = gpd.read_file("peru_provincial_simple.geojson")



# For departmental map, merge with df_dpto

gpdpto_merged = gpdpto.merge(df_dpto, left_on='NOMBDEP', right_on='DEPARTAMENTO', how='left')
gpprovincia_merged = gpprovincia.merge(df_provincia, left_on='NOMBPROV', right_on='PROVINCIA', how='left')

# Function to create and save winner map
def create_winner_map(gdf, title, filename):
    fig, ax = plt.subplots(1, 1, figsize=(15, 10))
    
    # Define colors: red for P1, orange for P2, light gray for empate/missing
    def get_color(ganador):
        if ganador == 'P1':
            return 'red'
        elif ganador == 'P2':
            return 'orange'
        else:
            return 'lightgrey'  # For empate or missing values
    
    # Apply color function
    gdf['color'] = gdf['ganador'].apply(get_color)
    
    # Plot the map
    gdf.plot(color=gdf['color'],
             linewidth=0.8,
             ax=ax,
             edgecolor='0.8',
             legend=False)  # We'll create a custom legend
    
    # Create custom legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='red', edgecolor='0.8', label='Gana P1 (VOTOS_P1 > VOTOS_P2)'),
        Patch(facecolor='orange', edgecolor='0.8', label='Gana P2 (VOTOS_P2 > VOTOS_P1)'),
        Patch(facecolor='lightgrey', edgecolor='0.8', label='Empate o datos faltantes')
    ]
    ax.legend(handles=legend_elements, loc='lower left')
    
    ax.set_title(title, fontsize=16)
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved {filename}")

# Create departmental winner map
create_winner_map(gpdpto_merged, 
                  'Mapa Departamental - Ganador por Votos (P1 vs P2)', 
                  'mapa_departamental_ganador.png')

# Create provincial winner map
create_winner_map(gpprovincia_merged, 
                  'Mapa Provincial - Ganador por Votos (P1 vs P2)', 
                  'mapa_provincial_ganador.png')

print("Winner maps generated successfully!")