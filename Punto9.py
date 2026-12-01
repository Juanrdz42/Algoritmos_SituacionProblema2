import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from math import isfinite
from pathlib import Path
from tempfile import NamedTemporaryFile

from Punto3 import calcular_distancias_fuentes, sectorizar
from Punto1 import leer_grafo
from Punto2 import calcular_longitudes
from Punto4 import nodos_mas_lejanos
from Punto5 import flujo_por_sector
from Punto6 import recorrido_muestreo

# Punto 9. Vista básica de la red
"""La página recibe un archivo de la red y muestra el resultado de los
puntos 1 a 6. También permite editar la red y, después de cada cambio, vuelve
a calcular todo. El servidor utiliza las funciones de Python del proyecto para
hacer los cálculos y envía los resultados al navegador, que dibuja el mapa.

ServidorRed atiende las solicitudes de la página. do_GET entrega el HTML
y el CSS. do_POST valida el archivo, carga la instancia y calcula longitudes,
sectores, nodos más lejanos, flujo máximo y el recorrido de muestreo.
enviar_json convierte el resultado o el error a JSON. responder envía el
contenido con su tipo y el código de estado.
"""


class ServidorRed(BaseHTTPRequestHandler):
    def do_GET(self):
        paginas = {
            "/": ("index.html", "text/html; charset=utf-8"),
            "/estilos.css": ("estilos.css", "text/css; charset=utf-8"),
        }
        if self.path not in paginas:
            self.send_error(404)
            return

        nombre, tipo = paginas[self.path]
        archivo = Path(__file__).parent / "web" / nombre
        self.responder(200, tipo, archivo.read_bytes())

    def do_POST(self):
        if self.path != "/analizar":
            self.send_error(404)
            return

        try:
            tamano = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            tamano = 0
        if not 0 < tamano <= 1024 * 1024:
            self.enviar_json(400, {"error": "Selecciona un archivo de texto de hasta 1 MB."})
            return

        try:
            with NamedTemporaryFile() as archivo:
                archivo.write(self.rfile.read(tamano))
                archivo.flush()
                red = leer_grafo(archivo.name)

            tuberias = calcular_longitudes(red)
            if any(not isfinite(valor) for punto in red["nodos"].values() for valor in punto):
                raise ValueError("Coordenadas inválidas.")
            if any(not isfinite(c) or not isfinite(l) for _, _, c, l in tuberias):
                raise ValueError("Capacidades o longitudes inválidas.")
            distancias = calcular_distancias_fuentes(red["grafo"], red["fuentes"])
            sectores, cerradas = sectorizar(red["grafo"], red["fuentes"], distancias)
            lejanos = nodos_mas_lejanos(sectores, distancias)
            flujos = flujo_por_sector(red["aristas"], sectores, lejanos)
        except (ValueError, KeyError, OverflowError):
            self.enviar_json(400, {"error": "El archivo no tiene el formato de una instancia de la red."})
            return

        # Si un cambio deja nodos sin conexión con la oficina, no hay recorrido.
        try:
            recorrido = recorrido_muestreo(red["grafo"], red["oficina"], 1000, 27)
        except ValueError:
            recorrido = None

        self.enviar_json(200, {
            "nodos": red["nodos"],
            "fuentes": red["fuentes"],
            "tuberias": tuberias,
            "sectores": sectores,
            "cerradas": cerradas,
            "lejanos": lejanos,
            "flujos": flujos,
            "oficina": red["oficina"],
            "recorrido": recorrido,
        })

    def enviar_json(self, estado, datos):
        self.responder(estado, "application/json", json.dumps(datos).encode("utf-8"))

    def responder(self, estado, tipo, contenido):
        self.send_response(estado)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(contenido)))
        self.end_headers()
        self.wfile.write(contenido)


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", 8000), ServidorRed) as servidor:
        print("Red de agua disponible en http://127.0.0.1:8000", flush=True)
        try:
            servidor.serve_forever()
        except KeyboardInterrupt:
            pass
