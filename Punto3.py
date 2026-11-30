from queue import PriorityQueue

# Punto 3. Sectorización
"""Cada sector reúne los nodos que quedan más cerca de la misma fuente al
seguir las tuberías. Se usa Dijkstra porque las longitudes son no negativas y
una sola ejecución desde una fuente calcula la distancia a todos los nodos.

dijkstra calcula esas distancias y los predecesores de cada camino.
calcular_distancias_fuentes guarda un resultado por fuente para reutilizarlo.
sectorizar compara las distancias, elige la fuente con menor ID si hay empate
y devuelve los sectores y las conexiones que se cierran entre ellos.
"""
def sectorizar(grafo, fuentes, distancias_por_fuente=None):
    fuentes = sorted(fuentes)
    if distancias_por_fuente is None:
        distancias_por_fuente = calcular_distancias_fuentes(grafo, fuentes)

    sectores = {fuente: [] for fuente in fuentes}
    fuente_por_nodo = {}

    for nodo in grafo:
        distancia_minima = float("inf")

        if nodo in sectores:
            fuente_por_nodo[nodo] = nodo
        else:
            for fuente in fuentes:
                distancia = distancias_por_fuente[fuente][nodo]
                if distancia < distancia_minima:
                    distancia_minima = distancia
                    fuente_por_nodo[nodo] = fuente

        if nodo in fuente_por_nodo:
            sectores[fuente_por_nodo[nodo]].append(nodo)

    tuberias_cerradas = []
    for nodo, vecinos in grafo.items():
        for vecino in vecinos:
            if nodo < vecino and fuente_por_nodo.get(nodo) != fuente_por_nodo.get(vecino):
                tuberias_cerradas.append((nodo, vecino))

    return sectores, tuberias_cerradas


def calcular_distancias_fuentes(grafo, fuentes):
    distancias_por_fuente = {}
    for fuente in fuentes:
        distancias_por_fuente[fuente], _ = dijkstra(grafo, fuente)

    return distancias_por_fuente


def dijkstra(grafo, origen):
    distancias = {nodo: float("inf") for nodo in grafo}
    predecesores = {nodo: None for nodo in grafo}
    procesado = {nodo: False for nodo in grafo}

    distancias[origen] = 0
    cola = PriorityQueue()
    cola.put((0, origen))

    while not cola.empty():
        distancia_actual, nodo = cola.get()

        if procesado[nodo]:
            continue

        procesado[nodo] = True

        for vecino, datos in grafo[nodo].items():
            nueva_distancia = distancia_actual + datos["weight"]

            if not procesado[vecino] and nueva_distancia < distancias[vecino]:
                distancias[vecino] = nueva_distancia
                predecesores[vecino] = nodo
                cola.put((nueva_distancia, vecino))

    return distancias, predecesores
