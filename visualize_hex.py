import geopandas as gpd
import matplotlib.pyplot as plt

# Load the hexagonal GeoJSON with values
hex_gdf = gpd.read_file("peru_hexagonal_with_values.geojson")
print("Loaded hexagonal data with values, shape:", hex_gdf.shape)
print("Columns:", hex_gdf.columns.tolist())
print("N_ELEC_HABIL stats:")
print(hex_gdf['N_ELEC_HABIL'].describe())

# Plot
fig, ax = plt.subplots(1, 1, figsize=(12, 10))
hex_gdf.plot(column='N_ELEC_HABIL', 
             cmap='YlOrRd', 
             linewidth=0.1, 
             edgecolor='gray',
             legend=True,
             ax=ax,
             legend_kwds={'label': "N_ELEC_HABIL by Department",
                          'orientation': "horizontal"})

ax.set_title('Perú Hexagonal Map - N_ELEC_HABIL by Department')
ax.set_axis_off()
plt.tight_layout()
plt.savefig('peru_hexagonal_n_elect.png', dpi=150, bbox_inches='tight')
print("Map saved as peru_hexagonal_n_elect.png")
plt.show()