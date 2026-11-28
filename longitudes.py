import math
# Punto 2. Longitud de las tuberías
"""Agrega la distancia euclidiana a cada arista y al grafo para Dijkstra.
    Devuelve una lista de tuplas (origen, destino, capacidad, longitud).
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
