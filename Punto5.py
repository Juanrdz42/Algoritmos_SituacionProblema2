from queue import Queue

# Punto 5. Flujo máximo por sector
"""Para saber cuánto flujo puede llegar al nodo más lejano, se usan solo las
tuberías de su sector. Como el agua puede circular en cualquiera de los dos
sentidos, la capacidad se registra en ambos sentidos y al final se obtiene
el flujo neto de cada conexión.

flujo_por_sector prepara la matriz de capacidades y reporta el flujo total
y el uso de cada tubería. Si hay tuberías paralelas, reparte su uso en el
orden del archivo. edmonds_karp aumenta el flujo mientras exista un camino
disponible. bfs busca ese camino y calcula cuánto flujo más puede pasar por él.
"""


def flujo_por_sector(aristas, sectores, nodos_lejanos):
    resultados = []

    for fuente, destino, _ in nodos_lejanos:
        nodos = sectores[fuente]
        indices = {nodo: i for i, nodo in enumerate(nodos)}
        tuberias = [(u, v, capacidad) for u, v, capacidad in aristas
                    if u in indices and v in indices]
        matriz = [[0] * len(nodos) for _ in nodos]

        for u, v, capacidad in tuberias:
            i, j = indices[u], indices[v]
            if i != j:
                matriz[i][j] += capacidad
                matriz[j][i] += capacidad

        flujo_maximo, residual = edmonds_karp(matriz, indices[fuente], indices[destino])
        flujo_restante = {}
        usos = []

        for u, v, capacidad in tuberias:
            i, j = sorted((indices[u], indices[v]))
            conexion = (i, j)
            if conexion not in flujo_restante:
                flujo_restante[conexion] = matriz[i][j] - residual[i][j]

            pendiente = flujo_restante[conexion]
            utilizado = min(capacidad, abs(pendiente))
            if pendiente < 0:
                usos.append((nodos[j], nodos[i], utilizado, capacidad))
                flujo_restante[conexion] += utilizado
            else:
                usos.append((nodos[i], nodos[j], utilizado, capacidad))
                flujo_restante[conexion] -= utilizado

        resultados.append({
            "origen": fuente,
            "destino": destino,
            "flujo_maximo": flujo_maximo,
            "tuberias": usos,
        })

    return resultados


def edmonds_karp(matriz, origen, destino):
    residual = [fila[:] for fila in matriz]
    flujo_maximo = 0

    if origen == destino:
        return flujo_maximo, residual

    while True:
        camino, aumento = bfs(residual, origen, destino)
        if not camino:
            break

        for u, v in zip(camino, camino[1:]):
            residual[u][v] -= aumento
            residual[v][u] += aumento

        flujo_maximo += aumento

    return flujo_maximo, residual


def bfs(residual, origen, destino):
    predecesor = [-1] * len(residual)
    predecesor[origen] = origen
    cola = Queue()
    cola.put(origen)

    while not cola.empty() and predecesor[destino] == -1:
        u = cola.get()
        for v, capacidad in enumerate(residual[u]):
            if capacidad > 0 and predecesor[v] == -1:
                predecesor[v] = u
                cola.put(v)

    if predecesor[destino] == -1:
        return [], 0

    camino = [destino]
    aumento = float("inf")
    v = destino

    while v != origen:
        u = predecesor[v]
        aumento = min(aumento, residual[u][v])
        camino.append(u)
        v = u

    camino.reverse()
    return camino, aumento
