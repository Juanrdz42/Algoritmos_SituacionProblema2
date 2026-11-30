# Punto 4. Frescura del agua
"""La distancia por tuberías sirve como medida de lo que tarda el agua en
llegar. Por eso, en cada sector se busca el nodo con mayor distancia a su
fuente usando los caminos mínimos ya calculados.

nodos_mas_lejanos devuelve la fuente, el nodo más lejano y su distancia para
cada sector. Si hay empate, elige el nodo con menor ID.
"""
def nodos_mas_lejanos(sectores, distancias_por_fuente):
    resultados = []

    for fuente, nodos in sectores.items():
        distancias = distancias_por_fuente[fuente]
        lejano = min(nodos, key=lambda nodo: (-distancias[nodo], nodo))
        resultados.append((fuente, lejano, distancias[lejano]))

    return resultados
