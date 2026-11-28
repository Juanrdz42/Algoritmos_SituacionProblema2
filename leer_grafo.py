# Punto 1. Lectura de la red
"""Lee una instancia y devuelve la red, 
las fuentes y los datos de expansión."""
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
