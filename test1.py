import matplotlib.pyplot as plt
import numpy as np
## ya es para lo de GIS
import geopandas as gpd
from shapely.geometry import Polygon
#usar ya los mapas de fondo
import contextily as ctx
#para lo de google earth 
import simplekml

#para el pdf 
from reportlab.platypus import *
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import letter, landscape

#para la tabla del pdf 
from reportlab.platypus import Table,Spacer
from reportlab.platypus import TableStyle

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
def puntos_tabla(puntos):
    tabla = [["Vertice", "X", "Y", "Distancia"]]
    
    for i in range(len(puntos)):
        if(i!=len(puntos)-1):
            dis = distacnia(puntos[i], puntos[i+1]) ** 0.5
          #  print(f"Distancia entre punto {i+1} y punto {i+2}: {suma}")
            j=i+1
            k=i+2
        else:
            dis= distacnia(puntos[i], puntos[0]) ** 0.5
            j=i+1
            k=0
            #print(f"Distancia entre punto {i+1} y punto {1}: {suma}")
            
        tabla.append([
        f"{j}- {k}",
        f"{puntos[i][0]:.3f}",
        f"{puntos[i][1]:.3f}",
        f"{dis:.3f}"
    ])
    return tabla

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


#print('Area triangulos', area_total(puntos))
#print('Area Gauss', area_total_gauss(puntos))
#print('Perimetro', distancia_total(puntos))


## basiamente es para cerrar el poligono, es decir, para que el ultimo punto sea el mismo que el primero
x = np.append(x, x[0])
y = np.append(y, y[0])

#print('Error de cierre', error_cierre(puntos))







poligono= Polygon(puntos)

datos_geograficos = gpd.GeoDataFrame(geometry=[poligono], crs="EPSG:32614") # EPSG:32614 es sistema de coordenadas UTM zona 14N
datos_web = datos_geograficos.to_crs(epsg=3857) # EPSG:3857 es el sistema de coordenadas web mercator utilizado en google maps y otros 
datos_google = datos_geograficos.to_crs(epsg=4326) # EPSG:4326 es el sistema de coordenadas geograficas utilizado en google earth, es decir, latitud y longitud.



poligono_solido= datos_web.plot(alpha=0.3, edgecolor='red', facecolor='blue')
limites = datos_web.total_bounds

espacio=0
if(area_total(puntos)<1000):
    espacio=20
else:
    espacio=50
    
poligono_solido.set_xlim(
    limites[0]-espacio,
    limites[2]+espacio
)

poligono_solido.set_ylim(
    limites[1]-espacio,
    limites[3]+espacio
)

coordenadas_web = list(datos_web.geometry[0].exterior.coords)
coordenadas_google = list(datos_google.geometry[0].exterior.coords)

for i in range(len(coordenadas_web)-1):

    x_w, y_w = coordenadas_web[i]

    poligono_solido.text(
        x_w,
        y_w,
        f"P{i+1}",
        fontsize=14,
        color="white",
        #fontweight="bold",
        ha="center",
        va="center"
    )
centro = datos_web.centroid.iloc[0] #centro del terreno 
"""
poligono_solido.text(
    centro.x,
    centro.y,
    f"Area: {area_total(puntos):.2f} m²\nPerimetro: {distancia_total(puntos):.2f} m",
    fontsize=12,
    color="white",
    fontweight="bold",
    bbox=dict(facecolor="black", alpha=0.7)
)
"""
#ctx.add_basemap(poligono_solido, source=ctx.providers.OpenStreetMap.Mapnik, zoom=18) # el de google maps 
ctx.add_basemap( poligono_solido,source=ctx.providers.Esri.WorldImagery, zoom=17) #soource es el provedor del mapa de fondo, en este caso es CartoDB Positron

#print(ctx.__version__)
#print(ctx.providers.Esri.WorldImagery)
#print(datos_web.crs)
#print(datos_web.centroid)
plt.savefig("terreno.png", dpi=300)#dpi= calidad 
plt.show()



plt.plot(x, y, marker='.')
for i in range(len(puntos)):
    plt.text(puntos[i][0], puntos[i][1], f"{i+1}")
plt.savefig("terreno_plot.png", dpi=300, bbox_inches='tight')#dpi= calidad    
plt.show()
#print(x, y)
##
#ahora se supone que tengo las coordenas UTM, entonces tengo que convertirlas a coordenadas geograficas (latitud y longitud) para poder usarlas en google earth, ya que google earth utiliza coordenadas geograficas.
##

googleeaarth = simplekml.Kml() #esta vacio 
poligono_kml = googleeaarth.newpolygon(name="Poligono") #se crea un nuevo poligono en el kml con el nombre "Poligono"
poligono_kml.outerboundaryis = coordenadas_google # coordenadas_google es la lista de coordenadas en formato (latitud, longitud) que se obtiene al convertir las coordenadas UTM a geograficas
#print(coordenadas_google)
googleeaarth.save("Poligono.kml")



#### para el pdf 

archivo_pdf = SimpleDocTemplate("informe.pdf", pagesize=landscape(letter)) #landscape para fromato horiznotal 
elemtos=[]

elemtos.append(Paragraph("Informe del terreno", style=ParagraphStyle(name="Titulo", fontSize=18, alignment=1, spaceAfter=20)))

#elemtos.append( Image("terreno_plot.png", width=400,height=300) )
tabla_pdf= Table(puntos_tabla(puntos))
tabla_pdf.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
    ('GRID', (0, 0), (-1, -1), 1, colors.black),
]))
tabla_general= Table([
    [tabla_pdf, Image("terreno_plot.png", width=400, height=300)]
])
tabla_general.setStyle(TableStyle([
    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ('ALIGN', (0,0), (-1,-1), 'CENTER'),
]))
elemtos.append(tabla_general)
elemtos.append(Paragraph(f"Area del terreno: {area_total(puntos):.2f} m²", style=ParagraphStyle(name="Normal", fontSize=12, spaceAfter=10)))
elemtos.append(Paragraph(f"Perimetro del terreno: {distancia_total(puntos):.2f} m", style=ParagraphStyle(name="Normal", fontSize=12, spaceAfter=10)))
#elemtos.append(tabla_pdf)
elemtos.append(PageBreak())
elemtos.append(Paragraph("Imagen satelital", style=ParagraphStyle(name="Titulo2",fontSize=16, alignment=1)))


elemtos.append(Image( "terreno.png",width=450, height=350))
archivo_pdf.build(elemtos)
print("don")