from argparse import ArgumentParser
from copy import deepcopy
from pathlib import Path

from Punto3 import calcular_distancias_fuentes, sectorizar
from Punto4 import nodos_mas_lejanos
from Punto5 import flujo_por_sector
from Punto1 import leer_grafo
from Punto2 import calcular_longitudes, distancia
from Punto6 import floyd, recorrido_muestreo

# Punto 7. Expansión de la red
"""Se hace una copia de la red para poder comparar el antes y el después.
Cada nodo nuevo se conecta al nodo más cercano de la red original que no sea
fuente. Para esa conexión se usa la distancia por coordenadas. Para comparar
oficinas, las visitas se reparten según la distancia por la red y se elige
la sede con la menor suma de las distancias de ambos recorridos.

ampliar_red agrega los nodos y devuelve sus tuberías nuevas con sus longitudes.
analizar_red junta los cálculos de los puntos anteriores y analizar_expansion
los ejecuta en ambas versiones de la red. comparar_oficinas calcula los dos
recorridos de cada sede candidata con la misma semilla y el mismo límite de
rondas. Eso permite comparar la propuesta con la mejor opción encontrada.

escribir_recorrido muestra la ruta, los tramos y el total. escribir_resultados
ordena las salidas por punto. guardar_comparacion escribe los archivos del
antes y del después con el nombre de la instancia.
"""


def ampliar_red(red):
    ampliada = deepcopy(red)
    nodos = ampliada["nodos"]
    grafo = ampliada["grafo"]
    candidatos = sorted(set(nodos) - set(red["fuentes"]))
    if red["nuevos_nodos"] and not candidatos:
        raise ValueError("Se necesita un nodo existente que no sea fuente.")

    nuevas_tuberias = []
    for nodo, (x, y, capacidad) in enumerate(red["nuevos_nodos"], start=max(nodos) + 1):
        punto = (x, y)
        vecino = min(candidatos, key=lambda candidato: distancia(punto, nodos[candidato]))
        nodos[nodo] = punto
        conexion = {}
        grafo[nodo] = {vecino: conexion}
        grafo[vecino][nodo] = conexion
        ampliada["aristas"].append((nodo, vecino, capacidad))
        nuevas_tuberias.append((nodo, vecino, capacidad, distancia(punto, nodos[vecino])))

    return ampliada, nuevas_tuberias


def comparar_oficinas(red, matrices, iteraciones, semilla):
    grafo = red["grafo"]
    oficina = red["oficina"]
    nodos = list(grafo)
    indices = {nodo: i for i, nodo in enumerate(nodos)}
    distancias, _ = matrices
    opciones = {}

    for candidata in sorted(grafo):
        if candidata == oficina:
            continue

        grupos = {oficina: [oficina], candidata: [candidata]}
        for nodo in nodos:
            if nodo in grupos:
                continue
            i = indices[nodo]
            grupo = oficina
            if distancias[indices[candidata]][i] < distancias[indices[oficina]][i]:
                grupo = candidata
            grupos[grupo].append(nodo)

        recorridos = {}
        for sede, asignados in grupos.items():
            recorridos[sede] = recorrido_muestreo(
                grafo, sede, iteraciones, semilla,
                nodos_asignados=asignados, matrices=matrices,
            )

        opciones[candidata] = {
            "grupos": grupos,
            "recorridos": recorridos,
            "distancia_total": sum(recorrido[2] for recorrido in recorridos.values()),
        }

    propuesta = red["nueva_oficina"]
    if propuesta not in opciones:
        raise ValueError("La oficina propuesta debe ser distinta de la oficina actual.")

    mejor = min(opciones, key=lambda nodo: (opciones[nodo]["distancia_total"], nodo))
    return {
        "propuesta": propuesta,
        "mejor": mejor,
        "opciones": opciones,
    }


def analizar_red(red, iteraciones=1000, semilla=27):
    grafo, fuentes = red["grafo"], red["fuentes"]
    tuberias = calcular_longitudes(red)
    distancias = calcular_distancias_fuentes(grafo, fuentes)
    sectores, cerradas = sectorizar(grafo, fuentes, distancias)
    lejanos = nodos_mas_lejanos(sectores, distancias)
    nodos = list(grafo)
    indices = {nodo: i for i, nodo in enumerate(nodos)}
    matrices = floyd(grafo, nodos, indices)
    recorrido = recorrido_muestreo(grafo, red["oficina"], iteraciones, semilla, matrices=matrices)

    return {
        "red": red,
        "tuberias": tuberias,
        "sectores": sectores,
        "cerradas": cerradas,
        "lejanos": lejanos,
        "flujos": flujo_por_sector(red["aristas"], sectores, lejanos),
        "recorrido": recorrido,
    }, matrices


def analizar_expansion(archivo, iteraciones=1000, semilla=27):
    red = leer_grafo(archivo)
    ampliada, nuevas_tuberias = ampliar_red(red)
    antes, _ = analizar_red(red, iteraciones, semilla)
    despues, matrices = analizar_red(ampliada, iteraciones, semilla)
    despues["nuevas_tuberias"] = nuevas_tuberias
    despues["oficinas"] = comparar_oficinas(ampliada, matrices, iteraciones, semilla)
    return antes, despues


def escribir_recorrido(salida, recorrido):
    ruta, tramos, total = recorrido
    print("Ruta:", " -> ".join(map(str, ruta)), file=salida)
    print("Longitud de cada tramo:", file=salida)
    for u, v, longitud in tramos:
        print(f"  {u} -> {v}: {longitud:.2f}", file=salida)
    print(f"Distancia total: {total:.2f}", file=salida)


def escribir_resultados(archivo, resultado):
    red = resultado["red"]
    with archivo.open("w", encoding="utf-8") as salida:
        print("Punto 1. Red de distribución", file=salida)
        print(f"Nodos: {len(red['nodos'])} | Tuberías: {len(red['aristas'])}", file=salida)
        print(f"Fuentes: {red['fuentes']} | Oficina: {red['oficina']}", file=salida)

        print("\nPunto 2. Longitud de las tuberías", file=salida)
        for u, v, capacidad, longitud in resultado["tuberias"]:
            print(f"{u}-{v}: capacidad {capacidad:g}, longitud {longitud:.2f}", file=salida)

        print("\nPunto 3. Sectorización", file=salida)
        for fuente, nodos in resultado["sectores"].items():
            print(f"Fuente {fuente}: {sorted(nodos)}", file=salida)
        print("Conexiones cerradas:", resultado["cerradas"], file=salida)

        print("\nPunto 4. Frescura del agua", file=salida)
        for fuente, nodo, longitud in resultado["lejanos"]:
            print(f"Fuente {fuente}: nodo {nodo}, distancia {longitud:.2f}", file=salida)

        print("\nPunto 5. Flujo máximo por sector", file=salida)
        for flujo in resultado["flujos"]:
            print(f"{flujo['origen']} -> {flujo['destino']}: {flujo['flujo_maximo']:g}", file=salida)
            for u, v, usado, capacidad in flujo["tuberias"]:
                print(f"  {u} -> {v}: {usado:g} de {capacidad:g}", file=salida)

        print("\nPunto 6. Muestreo con la oficina actual", file=salida)
        escribir_recorrido(salida, resultado["recorrido"])

        if "oficinas" in resultado:
            print("\nPunto 7. Expansión y segunda oficina", file=salida)
            for u, v, capacidad, longitud in resultado["nuevas_tuberias"]:
                print(f"Nueva tubería {u}-{v}: capacidad {capacidad:g}, longitud {longitud:.2f}", file=salida)
            oficinas = resultado["oficinas"]
            print("Criterio: menor suma de las distancias de los dos recorridos.", file=salida)
            for etiqueta, sede in (("Propuesta", oficinas["propuesta"]),
                                   ("Mejor encontrada", oficinas["mejor"])):
                opcion = oficinas["opciones"][sede]
                diferencia = opcion["distancia_total"] - resultado["recorrido"][2]
                print(f"\n{etiqueta}: nodo {sede}. Distancia combinada: {opcion['distancia_total']:.2f}", file=salida)
                print(f"Cambio frente a una oficina en la red ampliada: {diferencia:+.2f}", file=salida)
                for oficina, recorrido in opcion["recorridos"].items():
                    print(f"Oficina {oficina}. Nodos asignados: {sorted(opcion['grupos'][oficina])}", file=salida)
                    escribir_recorrido(salida, recorrido)


def guardar_comparacion(archivo, carpeta="resultados"):
    antes, despues = analizar_expansion(archivo)
    rutas = []
    for etapa, resultado in (("antes", antes), ("despues", despues)):
        destino = Path(carpeta) / etapa / Path(archivo).name
        destino.parent.mkdir(parents=True, exist_ok=True)
        escribir_resultados(destino, resultado)
        rutas.append(destino)

    return rutas


if __name__ == "__main__":
    parser = ArgumentParser(description="Compara la red antes y después de agregar nodos.")
    parser.add_argument("archivos", nargs="+", help="Instancias de la red en formato de texto")
    args = parser.parse_args()
    for archivo in args.archivos:
        for resultado in guardar_comparacion(archivo):
            print(resultado)
