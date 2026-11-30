import math
# Punto 2. Longitud de las tuberías
"""La longitud de cada tubería se calcula a partir de las coordenadas de sus
extremos. Se usa la distancia euclidiana porque el archivo solo da la
ubicación de esos dos puntos.

distancia obtiene la longitud de un segmento. calcular_longitudes arma una
lista con los extremos, la capacidad y la longitud de cada tubería. También
guarda la longitud como peso en el grafo para usarla en los caminos más cortos.
"""

def distancia(p1, p2):

    return math.sqrt(
        (p1[0] - p2[0])**2 +
        (p1[1] - p2[1])**2
    )

def calcular_longitudes(red):
    
    nodos = red["nodos"]
    grafo = red["grafo"]
    aristas_con_longitud = []

    for origen, destino, capacidad in red["aristas"]:
        longitud = distancia(nodos[origen], nodos[destino])
        aristas_con_longitud.append((origen, destino, capacidad, longitud))
        grafo[origen][destino]["weight"] = longitud
        grafo[destino][origen]["weight"] = longitud

    return aristas_con_longitud
