import geopandas as gpd
from shapely.geometry import Polygon, Point
import numpy as np

def crear_hexagono(central_point, size):
    """Genera un polígono hexagonal alrededor de un punto."""
    points = []
    for i in range(6):
        angle_deg = 60 * i - 30
        angle_rad = np.pi / 180 * angle_deg
        points.append((central_point[0] + size * np.cos(angle_rad),
                       central_point[1] + size * np.sin(angle_rad)))
    return Polygon(points)

# Carga tu geojson irregular
peru = gpd.read_file("peru_departamental_simple.geojson")

# Determinar los límites (xmin, ymin, xmax, ymax)
xmin, ymin, xmax, ymax = peru.total_bounds

# Definir el tamaño del hexágono (en las unidades de tu mapa, ej. grados)
size = 0.5

# Generar una cuadrícula de puntos centrados para los hexágonos
# Espaciado entre centros en dirección x: size * sqrt(3)
# Espaciado entre centros en dirección y: size * 3/2
hex_width = size * np.sqrt(3)
hex_height = size * 3 / 2

# Lista para almacenar los polígonos hexagonales que intersectan con Perú
hexagons = []

# Iterar sobre la cuadrícula de puntos
x = xmin
while x <= xmax:
    y = ymin
    while y <= ymax:
        # Para cada fila, desplazar en x cada otra fila para crear el patrón de panal
        offset = (hex_width / 2) if ((y - ymin) // hex_height) % 2 else 0
        center = (x + offset, y)
        hex_poly = crear_hexagono(center, size)
        # Solo agregar si el hexágono intersecta con Perú
        if hex_poly.intersects(peru.unary_union):
            # Intersección para recortar al límite de Perú
            intersection = hex_poly.intersection(peru.unary_union)
            if not intersection.is_empty:
                hexagons.append(intersection)
        y += hex_height
    x += hex_width

# Crear un GeoDataFrame con los hexágonos resultantes
hex_gdf = gpd.GeoDataFrame(geometry=hexagons, crs=peru.crs)

# Guardar el resultado en un nuevo archivo GeoJSON
hex_gdf.to_file("peru_hexagonal.geojson", driver='GeoJSON')

print(f"Generados {len(hexagons)} hexágonos que intersectan con Perú.")
print("Archivo guardado como 'peru_hexagonal.geojson'")