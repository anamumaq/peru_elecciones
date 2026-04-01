import pandas as pd
import geopandas as gpd

print("Loading data...")
# Load data with appropriate encoding
df = pd.read_csv("Resultados_2da_vuelta_Version_PCM.csv", sep=';', encoding='latin1', index_col=False)

# RELLENAR NA POR 0
numeric_cols = [
    'N_ELEC_HABIL'
]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors='coerce')
df[numeric_cols] = df[numeric_cols].fillna(0)

##print(df['PROVINCIA'].unique())
##print(df.head())
# Agregar N_ELEC_HABIL por departamento
df_dpto = (df
    .query('MESA_DE_VOTACION != "ANULADA"')
    .groupby('DEPARTAMENTO').agg({
        'N_ELEC_HABIL': 'sum'})
    .query('DEPARTAMENTO not in ["AFRICA","AMERICA","ASIA","EUROPA","OCEANIA"]')
    .reset_index()
)

df_provincia = (df
    .query('MESA_DE_VOTACION != "ANULADA"')
    .query('DEPARTAMENTO not in ["AFRICA","AMERICA","ASIA","EUROPA","OCEANIA"]')
    .groupby('PROVINCIA').agg({
        'N_ELEC_HABIL': 'sum'})
    .reset_index()
    .replace({'PROVINCIA': {
        'CA¿¿ETE':'CAÑETE',
        'NASCA':'NAZCA',
        #'PIURA':'PUIRA',
       # 'VICTOR FAFARDO':'VICTOR FAJARDO',
        'MARA¿¿ON':'MARAÑON',
        'DATEM DEL MARA¿¿ON':'DATEM DEL MARAÑON',
        'FERRE¿¿AFE':'FERREÑAFE',
        'ANTONIO RAIMONDI':'ANTONIO RAYMONDI'}})
)

df_distrito = (df
    .query('MESA_DE_VOTACION != "ANULADA"')
    .query('DEPARTAMENTO not in ["AFRICA","AMERICA","ASIA","EUROPA","OCEANIA"]')
    .groupby('DISTRITO').agg({
        'N_ELEC_HABIL': 'sum'})
    .reset_index()
)
gpprovincia = gpd.read_file("peru_provincial_simple.geojson")
##gpprovincia_merged = 
#print((gpprovincia
# .merge(df_provincia, left_on='NOMBPROV', right_on='PROVINCIA', how='left', indicator=True)
# .query('_merge == "left_only"'))[['NOMBPROV','FIRST_NOMB', 'PROVINCIA', '_merge']]
# )

#print(gpprovincia[gpprovincia['NOMBPROV'] == 'PUIRA'])

#print(gpprovincia[gpprovincia['FIRST_NOMB'] == 'AYACUCHO'])

#print(df.query('DEPARTAMENTO == "AYACUCHO"')['PROVINCIA'].unique())
#print(df_provincia.query('PROVINCIA == "VICTOR FAJARDO"'))

df_compara = (df
    .query('MESA_DE_VOTACION != "ANULADA"')
    .query('DEPARTAMENTO not in ["AFRICA","AMERICA","ASIA","EUROPA","OCEANIA"]')
    .groupby('PROVINCIA').agg({
        'VOTOS_P1': 'sum',
        'VOTOS_P2': 'sum',
        })
    .reset_index()
    .replace({'PROVINCIA': {
        'CA¿¿ETE':'CAÑETE',
        'NASCA':'NAZCA',
        'MARA¿¿ON':'MARAÑON',
        'DATEM DEL MARA¿¿ON':'DATEM DEL MARAÑON',
        'FERRE¿¿AFE':'FERREÑAFE',
        'ANTONIO RAIMONDI':'ANTONIO RAYMONDI'}})
)