import geopandas as gpd
import pandas as pd

# 1. Load departmental boundaries
dept_gdf = gpd.read_file("peru_departamental_simple.geojson")
print("Departmental GeoJSON loaded, shape:", dept_gdf.shape)

# 2. Load hexagonal grid
hex_gdf = gpd.read_file("peru_hexagonal.geojson")
print("Hexagonal GeoJSON loaded, shape:", hex_gdf.shape)

# 3. Load CSV and compute df_final (N_ELEC_HABIL per department)
df = pd.read_csv("Resultados_2da_vuelta_Version_PCM.csv", sep=';', encoding='latin1')
# Clean N_ELEC_HABIL
df['N_ELEC_HABIL'] = pd.to_numeric(df['N_ELEC_HABIL'], errors='coerce').fillna(0)
# Group by UBIGEO (which is department name in this CSV) and sum
df_final = df.groupby('UBIGEO')['N_ELEC_HABIL'].sum().reset_index()
# Filter to only Peruvian departments (from the departmental GeoJSON)
peruvian_depts = set(dept_gdf['NOMBDEP'].unique())
df_final = df_final[df_final['UBIGEO'].isin(peruvian_depts)]
print("df_final shape:", df_final.shape)
print("Sample df_final:")
print(df_final.head())

# 4. Merge df_final with departmental GeoJSON
dept_with_value = dept_gdf.merge(df_final, left_on='NOMBDEP', right_on='UBIGEO', how='left')
# Fill NaN with 0 (for departments with no data)
dept_with_value['N_ELEC_HABIL'] = dept_with_value['N_ELEC_HABIL'].fillna(0)
print("Departments with value shape:", dept_with_value.shape)

# 5. Spatial join: assign department value to each hexagon
# We'll join hex_gdf with dept_with_value on intersection
hex_with_value = hex_gdf.sjoin(dept_with_value[['NOMBDEP', 'N_ELEC_HABIL', 'geometry']], 
                                how='left', predicate='intersects')
# After sjoin, we have multiple rows per hexagon if it intersects multiple departments.
# We'll dissolve by hexagon index (the original index) and take the first N_ELEC_HABIL value.
# But note: sjoin adds a column 'index_right' which is the index of the matched department.
# We'll group by the left index (hexagon index) and take the first value.
hex_with_value = hex_with_value.groupby(level=0).first().reset_index(drop=True)
# Now we have the same number of rows as hex_gdf, with the department value from the first match.
print("Hex with value shape:", hex_with_value.shape)

# 6. Save the result
hex_with_value.to_file("peru_hexagonal_with_values.geojson", driver='GeoJSON')
print("Saved peru_hexagonal_with_values.geojson")