import random
from itertools import combinations

# Punto 6. Recorrido de muestreo
"""El recorrido sale de la oficina, visita todos los nodos y regresa.
Se empieza por visitar el nodo pendiente más cercano. A partir de ese orden
se prueban intercambios de dos visitas y se acepta el primero que acorta
la distancia. Así se aprovecha una ruta inicial corta y se evita revisar
todos los órdenes posibles.

floyd calcula los caminos mínimos y guarda cómo reconstruirlos.
orden_por_cercania arma la primera ruta usando las distancias de Floyd.
hill_climbing mantiene fija la oficina y repite la búsqueda hasta que
ningún intercambio mejora el recorrido o se alcanza el límite de rondas.
distancia_recorrido suma todos los tramos, incluido el regreso.
recorrido_muestreo devuelve los nodos que se recorren por tuberías,
la longitud de cada tramo y la distancia total.
"""


def recorrido_muestreo(grafo, oficina, iteraciones=1000, semilla=None,
                       *, nodos_asignados=None, matrices=None):
    if oficina not in grafo:
        raise ValueError("La oficina debe ser un nodo de la red.")
    if iteraciones < 0:
        raise ValueError("La cantidad de iteraciones debe ser no negativa.")

    nodos = list(grafo)
    indices = {nodo: i for i, nodo in enumerate(nodos)}
    inicio = indices[oficina]
    if matrices is None:
        matrices = floyd(grafo, nodos, indices)
    distancias, siguientes = matrices

    asignados = nodos if nodos_asignados is None else nodos_asignados
    visitas = [indices[nodo] for nodo in asignados if nodo != oficina]
    if any(distancias[inicio][visita] == float("inf") for visita in visitas):
        raise ValueError("Hay nodos a los que no se puede llegar desde la oficina.")

    orden = orden_por_cercania(visitas, inicio, distancias)
    orden = hill_climbing(orden, distancias, iteraciones, semilla)

    ruta = [oficina]
    tramos = []
    origen = inicio
    for destino in orden[1:]:
        while origen != destino:
            siguiente = siguientes[origen][destino]
            u, v = nodos[origen], nodos[siguiente]
            tramos.append((u, v, grafo[u][v]["weight"]))
            ruta.append(v)
            origen = siguiente

    return ruta, tramos, sum(longitud for _, _, longitud in tramos)


def floyd(grafo, nodos, indices):
    n = len(nodos)
    distancias = [[float("inf")] * n for _ in nodos]
    siguientes = [[None] * n for _ in nodos]


    for i, nodo in enumerate(nodos):
        distancias[i][i] = 0
        siguientes[i][i] = i
        for vecino, datos in grafo[nodo].items():
            if vecino != nodo:
                j = indices[vecino]
                distancias[i][j] = datos["weight"]
                siguientes[i][j] = j

    for k in range(n):
        for i in range(n):
            for j in range(n):
                distancia = distancias[i][k] + distancias[k][j]
                if distancia < distancias[i][j]:
                    distancias[i][j] = distancia
                    siguientes[i][j] = siguientes[i][k]

    return distancias, siguientes


def orden_por_cercania(visitas, inicio, distancias):
    pendientes = set(visitas)
    orden = [inicio]

    while pendientes:
        actual = orden[-1]
        siguiente = min(pendientes, key=lambda nodo: (distancias[actual][nodo], nodo))
        orden.append(siguiente)
        pendientes.remove(siguiente)

    orden.append(inicio)
    return orden


def hill_climbing(orden, distancias, iteraciones, semilla):
    azar = random.Random(semilla)
    posiciones = list(range(1, len(orden) - 1))
    costo = distancia_recorrido(orden, distancias)

    for _ in range(iteraciones):
        azar.shuffle(posiciones)
        for a, b in combinations(posiciones, 2):
            orden[a], orden[b] = orden[b], orden[a]
            nuevo_costo = distancia_recorrido(orden, distancias)
            if nuevo_costo < costo - 1e-9:
                costo = nuevo_costo
                break
            orden[a], orden[b] = orden[b], orden[a]
        else:
            break

    return orden


def distancia_recorrido(orden, distancias):
    return sum(distancias[u][v] for u, v in zip(orden, orden[1:]))
