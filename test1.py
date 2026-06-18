import matplotlib.pyplot as plt
import numpy as np
## ya es para lo de GIS
import geopandas as gpd
from shapely.geometry import Polygon
#usar ya los mapas de fondo
import contextily as ctx

#puntos = [
 #   (429397.00, 2249112.00),
  #  (429418.50, 2249140.80),
   # (429472.00, 2249135.06),
    #(429466.00, 2249102.00)
#]

# distancia entre puntos
def leer_coordenadas(archivo):
    puntos = []
    with open(archivo, 'r') as f:
        for linea in f:
            x, y = map(float, linea.strip().split(','))
            puntos.append((x, y))
    return puntos


def distacnia(p1, p2):
    return (p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2


#dustancia total del poligono, semiperimetro del poligono
def distancia_total(puntos):
    total = 0
    for i in range(len(puntos)):   
        suma=0; 
        if(i!=len(puntos)-1):
            suma = distacnia(puntos[i], puntos[i+1]) ** 0.5
          #  print(f"Distancia entre punto {i+1} y punto {i+2}: {suma}")
        else:
            suma= distacnia(puntos[i], puntos[0]) ** 0.5
            #print(f"Distancia entre punto {i+1} y punto {1}: {suma}")
        
        total +=suma
    return total
def area_total_gauss(puntos):
    n = len(puntos)
    area = 0

    for i in range(n):
        x1, y1 = puntos[i]
        x2, y2 = puntos[(i + 1) % n]
        area += x1 * y2 - x2 * y1

    return abs(area) / 2


## triangulo de heron
def triangulo(p1, p2, p3):
    a = distacnia(p1, p2) ** 0.5
    b = distacnia(p2, p3) ** 0.5
    c = distacnia(p3, p1) ** 0.5
    s = (a + b + c) / 2
    return (s * (s - a) * (s - b) * (s - c)) ** 0.5

# area total del poligono

def area_total(puntos):
    total = 0
    for i in range(1, len(puntos) - 1):
        total += triangulo(puntos[0], puntos[i], puntos[i + 1])
    return total

def error_cierre(puntos):
    x1, y1 = puntos[0]
    x2, y2 = puntos[-1]
    return ((x2 - x1)**2 + (y2 - y1)**2) ** 0.5


puntos = leer_coordenadas('puntos.txt')
puntos = np.array(puntos)


x = puntos[:,0]
y = puntos[:,1]


print('Area triangulos', area_total(puntos))
print('Area Gauss', area_total_gauss(puntos))
print('Perimetro', distancia_total(puntos))


## basiamente es para cerrar el poligono, es decir, para que el ultimo punto sea el mismo que el primero
x = np.append(x, x[0])
y = np.append(y, y[0])

print('Error de cierre', error_cierre(puntos))







poligono= Polygon(puntos)

datos_geograficos = gpd.GeoDataFrame(geometry=[poligono], crs="EPSG:32614") # EPSG:32614 es sistema de coordenadas UTM zona 14N
datos_web = datos_geograficos.to_crs(epsg=3857) # EPSG:3857 es el sistema de coordenadas web mercator utilizado en google maps y otros 



poligono_solido= datos_web.plot(alpha=0.5, edgecolor='red', facecolor='blue')
limites = datos_web.total_bounds

poligono_solido.set_xlim(
    limites[0]-500,
    limites[2]+500
)

poligono_solido.set_ylim(
    limites[1]-500,
    limites[3]+500
)

coordenadas_web = list(datos_web.geometry[0].exterior.coords)

for i in range(len(coordenadas_web)-1):

    x, y = coordenadas_web[i]

    poligono_solido.text(
        x,
        y,
        f"P{i+1}",
        fontsize=14,
        color="white",
        #fontweight="bold",
        ha="center",
        va="center"
    )

#ctx.add_basemap(poligono_solido, source=ctx.providers.OpenStreetMap.Mapnik, zoom=18) # el de google maps 
ctx.add_basemap( poligono_solido,source=ctx.providers.Esri.WorldImagery, zoom=17) #soource es el provedor del mapa de fondo, en este caso es CartoDB Positron

#print(ctx.__version__)
#print(ctx.providers.Esri.WorldImagery)
#print(datos_web.crs)
#print(datos_web.centroid)

plt.show()
#print(datos_web.total_bounds)

#plt.scatter(puntos[:,0], puntos[:,1],marker='o')


#print(datos_geograficos.crs)
#print(datos_web.total_bounds)



###
#plt.plot(x, y, marker='.')

#for i in range(len(puntos)):
 #   plt.text(puntos[i][0], puntos[i][1], f"{i+1}")
#plt.show()
###
