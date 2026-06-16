import matplotlib.pyplot as plt
import numpy as np



puntos = [
    (429397.00, 2249112.00),
    (429418.50, 2249140.80),
    (429472.00, 2249135.06),
    (429466.00, 2249102.00)
]

# distancia entre puntos
def distacnia(p1, p2):
    return (p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2
#dustancia total del poligono, semiperimetro del poligono
def distancia_total(puntos):
    total = 0
    for i in range(len(puntos)):   
        suma=0; 
        if(i!=len(puntos)-1):
            suma = distacnia(puntos[i], puntos[i+1]) ** 0.5
            print(f"Distancia entre punto {i+1} y punto {i+2}: {suma}")
        else:
            suma= distacnia(puntos[i], puntos[0]) ** 0.5
            print(f"Distancia entre punto {i+1} y punto {1}: {suma}")
        
        total +=suma
    return total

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

puntos = np.array(puntos)

x = puntos[:,0]
y = puntos[:,1]

print('Area', area_total(puntos))
print('Perimetro', distancia_total(puntos))

## basiamente es para cerrar el poligono, es decir, para que el ultimo punto sea el mismo que el primero
x = np.append(x, x[0])
y = np.append(y, y[0])



#plt.scatter(puntos[:,0], puntos[:,1],marker='o')
plt.plot(x, y, marker='.')
plt.show()

