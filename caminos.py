from queue import PriorityQueue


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


# Punto 3. Sectorización
"""Divide la red en sectores abastecidos por una sola fuente.

    Dijkstra calcula las distancias por tuberías en una corrida por fuente.
    Cada nodo se asigna a la fuente más cercana (menor ID en caso de empate).
    Se cierran las tuberías que conectan sectores distintos.
"""
def sectorizar(grafo, fuentes):
    
    fuentes = sorted(fuentes)
    distancias_por_fuente = {}

    for fuente in fuentes:
        distancias_por_fuente[fuente], _ = dijkstra(grafo, fuente)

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
