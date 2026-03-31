import pandas as pd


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

print("Aggregating by department...")
# Agregar N_ELEC_HABIL por departamento
df_final = (df
    .query('MESA_DE_VOTACION != "ANULADA"')
    .groupby('DEPARTAMENTO').agg({
        'N_ELEC_HABIL': 'sum'})
    .query('DEPARTAMENTO not in ["AFRICA","AMERICA","ASIA","EUROPA","OCEANIA"]')
    .reset_index()
)

