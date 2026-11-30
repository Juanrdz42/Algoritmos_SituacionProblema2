from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from textwrap import wrap

import matplotlib.pyplot as plt

from Punto7 import analizar_expansion

# Punto 8. Gráficas de la red
"""Los nodos se dibujan con sus coordenadas para conservar la forma de la
red. Los sectores, el recorrido y las conexiones nuevas se muestran por
separado porque sería difícil distinguir todos esos datos en un solo mapa.

dibujar_conexiones traza las tuberías y dibujar_nodos coloca los puntos con
sus colores y símbolos. preparar_mapa ajusta la escala y agrega los IDs.
escribir_tabla pone las cifras a un lado para que el mapa siga siendo legible.

graficar_red muestra las capacidades y longitudes y resalta los nodos nuevos
cuando dibuja la red ampliada. graficar_sectores marca las fuentes, los nodos
más lejanos y los cierres. graficar_muestreo resalta los tramos usados y
muestra sus longitudes, las pasadas y el total. guardar_graficas guarda los
cuatro mapas en PNG para cada instancia.
"""


def dibujar_conexiones(eje, nodos, conexiones, color, grosor=1.2, estilo="-"):
    for u, v in conexiones:
        x1, y1 = nodos[u]
        x2, y2 = nodos[v]
        eje.plot((x1, x2), (y1, y2), color=color, linewidth=grosor,
                 linestyle=estilo, zorder=1)


def dibujar_nodos(eje, nodos, ids, color, marcador="o", tamano=30, etiqueta=None):
    puntos = [nodos[nodo] for nodo in ids]
    if puntos:
        x, y = zip(*puntos)
        eje.scatter(x, y, c=[color], marker=marcador, s=tamano,
                    edgecolors="white", linewidths=0.7, label=etiqueta, zorder=2)


def preparar_mapa(eje, nodos, titulo):
    eje.set_title(titulo, loc="left", pad=12)
    eje.set_aspect("equal", adjustable="box")
    eje.margins(0.09)
    eje.set_axis_off()
    for nodo, coordenadas in nodos.items():
        eje.annotate(str(nodo), coordenadas, xytext=(3, 5), textcoords="offset points",
                     fontsize=8, color="#142638", zorder=3)


def escribir_tabla(eje, titulo, encabezado, filas):
    eje.set_axis_off()
    eje.set_title(titulo, loc="left", pad=12)
    mitad = (len(filas) + 1) // 2

    for x, columna in ((0, filas[:mitad]), (0.52, filas[mitad:])):
        if columna:
            texto = "\n".join([encabezado, *columna])
            eje.text(x, 1, texto, transform=eje.transAxes, va="top",
                     family="monospace", fontsize=9, linespacing=1.22,
                     color="#142638")


def graficar_red(resultado, titulo):
    nodos = resultado["red"]["nodos"]
    tuberias = resultado["tuberias"]
    nuevas = resultado.get("nuevas_tuberias", [])
    ids_nuevos = {u for u, _, _, _ in nuevas}
    alto = max(7.5, 0.16 * ((len(tuberias) + 1) // 2) + 1.2)
    figura, (mapa, tabla) = plt.subplots(
        1, 2, figsize=(16, alto), gridspec_kw={"width_ratios": [1.55, 1]},
        layout="constrained",
    )

    dibujar_conexiones(mapa, nodos, ((u, v) for u, v, _, _ in tuberias), "#92a5b5")
    dibujar_nodos(mapa, nodos, nodos.keys() - ids_nuevos, "#315a76")
    if nuevas:
        dibujar_conexiones(mapa, nodos, ((u, v) for u, v, _, _ in nuevas), "#c35b19", 2.5)
        dibujar_nodos(mapa, nodos, sorted(ids_nuevos), "#c35b19", "D", 80, "Nodo nuevo")
        mapa.legend(loc="upper right", frameon=False)

    preparar_mapa(mapa, nodos, titulo)
    filas = []
    for u, v, capacidad, longitud in tuberias:
        marca = "*" if u in ids_nuevos or v in ids_nuevos else " "
        filas.append(f"{marca}{u:>2}-{v:<2} {capacidad:>7g} {longitud:>9.2f}")
    titulo_tabla = "Tuberías (* nueva)" if nuevas else "Tuberías"
    escribir_tabla(tabla, titulo_tabla, " Arista     Cap.  Longitud", filas)
    return figura


def graficar_sectores(resultado, nombre):
    nodos = resultado["red"]["nodos"]
    cerradas = set(resultado["cerradas"])
    figura, mapa = plt.subplots(figsize=(11, 8), layout="constrained")
    abiertas = [(u, v) for u, v, _, _ in resultado["tuberias"]
                if (min(u, v), max(u, v)) not in cerradas]
    dibujar_conexiones(mapa, nodos, abiertas, "#92a5b5")
    dibujar_conexiones(mapa, nodos, sorted(cerradas), "#c23c32", 2, "--")
    if cerradas:
        mapa.plot([], [], color="#c23c32", linestyle="--", label="Tubería cerrada")

    paleta = plt.get_cmap("tab10")
    for i, (fuente, lejano, _) in enumerate(resultado["lejanos"]):
        color = paleta(i % paleta.N)
        dibujar_nodos(mapa, nodos, resultado["sectores"][fuente], color,
                      etiqueta=f"Sector de la fuente {fuente}")
        dibujar_nodos(mapa, nodos, [fuente], color, "*", 190)
        dibujar_nodos(mapa, nodos, [lejano], color, "s", 85)

    mapa.scatter([], [], color="#315a76", marker="*", s=100, label="Fuente")
    mapa.scatter([], [], color="#315a76", marker="s", s=45, label="Nodo más lejano")
    preparar_mapa(mapa, nodos, f"{nombre} · Sectores de la red")
    mapa.legend(loc="upper center", bbox_to_anchor=(0.5, 0), ncol=3, frameon=False)
    return figura


def graficar_muestreo(resultado, nombre):
    nodos = resultado["red"]["nodos"]
    ruta, tramos, total = resultado["recorrido"]
    pasadas = Counter((min(u, v), max(u, v)) for u, v, _ in tramos)
    longitudes = {(min(u, v), max(u, v)): longitud for u, v, longitud in tramos}
    secuencia = "\n".join(wrap(" → ".join(map(str, ruta)), width=175))
    alto_mapa = max(7.5, 0.16 * ((len(pasadas) + 1) // 2) + 1.2)
    alto_secuencia = 0.21 * (secuencia.count("\n") + 1) + 0.55
    figura = plt.figure(figsize=(16, alto_mapa + alto_secuencia), layout="constrained")
    cuadricula = figura.add_gridspec(2, 2, width_ratios=[1.55, 1],
                                     height_ratios=[alto_mapa, alto_secuencia])
    mapa = figura.add_subplot(cuadricula[0, 0])
    tabla = figura.add_subplot(cuadricula[0, 1])
    detalle = figura.add_subplot(cuadricula[1, :])

    dibujar_conexiones(mapa, nodos,
                       ((u, v) for u, v, _, _ in resultado["tuberias"]), "#c4ced7")
    dibujar_conexiones(mapa, nodos, pasadas, "#176f86", 2.4)
    dibujar_nodos(mapa, nodos, nodos, "#315a76")
    dibujar_nodos(mapa, nodos, [ruta[0]], "#c35b19", "D", 100, "Oficina")
    mapa.legend(loc="upper right", frameon=False)
    preparar_mapa(mapa, nodos, f"{nombre} · Muestreo · Distancia total {total:,.2f}")

    filas = [f"{u:>2}-{v:<2} {longitudes[u, v]:>9.2f} {veces:>8}"
             for (u, v), veces in sorted(pasadas.items())]
    escribir_tabla(tabla, "Conexiones recorridas", "Arista  Longitud  Pasadas", filas)
    detalle.set_axis_off()
    detalle.set_title("Secuencia del recorrido", loc="left")
    detalle.text(0, 1, secuencia, transform=detalle.transAxes,
                 va="top", family="monospace", fontsize=8)
    return figura


def guardar_graficas(archivo, carpeta="resultados/graficas"):
    antes, despues = analizar_expansion(archivo)
    nombre = Path(archivo).stem
    destino = Path(carpeta) / nombre
    destino.mkdir(parents=True, exist_ok=True)

    figuras = {
        "red.png": graficar_red(antes, f"{nombre} · Red original"),
        "sectores.png": graficar_sectores(antes, nombre),
        "muestreo.png": graficar_muestreo(antes, nombre),
        "expansion.png": graficar_red(despues, f"{nombre} · Red ampliada"),
    }
    for nombre_imagen, figura in figuras.items():
        figura.savefig(destino / nombre_imagen, dpi=150)
        plt.close(figura)

    return destino


if __name__ == "__main__":
    parser = ArgumentParser(description="Genera las gráficas del punto 8.")
    parser.add_argument("archivos", nargs="+", help="Instancias de la red en formato de texto")
    args = parser.parse_args()
    for archivo in args.archivos:
        print(guardar_graficas(archivo))
