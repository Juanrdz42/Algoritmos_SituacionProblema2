# Punto 1. Lectura de la red
"""El archivo se lee por secciones porque cada una guarda datos distintos.
Los IDs del archivo sirven como llaves para encontrar las coordenadas y los
vecinos de cada nodo. Cada conexión se registra en ambos sentidos y las
tuberías se guardan en una lista para conservar todas las capacidades, incluso
si dos tuberías unen el mismo par de nodos.

leer_grafo devuelve los nodos, el grafo, las tuberías, las fuentes, la oficina
actual y los datos que se necesitan para ampliar la red.
"""
def leer_grafo(archivo):
    
    nodos = {}
    grafo = {}
    aristas = []
    fuentes = []
    nuevos_nodos = []

    with open(archivo, encoding="utf-8") as entrada:
        total_nodos, total_aristas = map(int, entrada.readline().split())
        seccion = ""
        oficina = None
        nueva_oficina = None

        for linea in entrada:
            linea = linea.strip()
            if not linea:
                continue

            if linea.startswith("["):
                seccion = linea
                continue

            if seccion == "[NODES]":
                id_nodo, x, y, es_fuente = linea.split()
                id_nodo = int(id_nodo)
                nodos[id_nodo] = (float(x), float(y))
                grafo[id_nodo] = {}
                if es_fuente == "1":
                    fuentes.append(id_nodo)
            elif seccion == "[EDGES]":
                origen, destino, capacidad = linea.split()
                origen, destino = int(origen), int(destino)
              
                aristas.append((origen, destino, float(capacidad)))
                conexion = grafo[origen].setdefault(destino, {})
                grafo[destino][origen] = conexion
            elif seccion in ("[OFFICE]", "[OFFICES]"):
                oficina = int(linea)
            elif seccion in ("[NEW]", "[NEW NODES]"):
                x, y, capacidad = map(float, linea.split())
                nuevos_nodos.append((x, y, capacidad))
            elif seccion == "[NEW OFFICE]":
                nueva_oficina = int(linea)

    if len(nodos) != total_nodos or len(aristas) != total_aristas:
        raise ValueError("La cantidad de nodos o aristas no coincide con el encabezado.")
    if oficina not in nodos or nueva_oficina not in nodos:
        raise ValueError("El ID de cada oficina debe corresponder a un nodo de la red.")

    return {
        "nodos": nodos,
        "grafo": grafo,
        "aristas": aristas,
        "fuentes": fuentes,
        "oficina": oficina,
        "nuevos_nodos": nuevos_nodos,
        "nueva_oficina": nueva_oficina,
    }
