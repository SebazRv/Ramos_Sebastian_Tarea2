"""Portal didáctico de pedidos. Solo utiliza la biblioteca estándar de Python."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def estado_por_tiempo(milisegundos):
    if milisegundos < 0:
        raise ValueError("El tiempo no puede ser negativo")
    return "saludable" if milisegundos <= 500 else "revisar"


def mantenimiento_habilitado(valor=None):
    if valor is None:
        valor = os.environ.get("MAINTENANCE_MODE", "false")
    return str(valor).strip().lower() in ("1", "true", "yes", "si", "sí")


class Manejador(BaseHTTPRequestHandler):
    def responder(self, codigo, contenido):
        datos = json.dumps(contenido).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def do_GET(self):
        if self.path == "/":
            self.responder(200, {
                "aplicacion": "portal-pedidos",
                "estado": "activo",
                "version": "1.0"
            })
            return
        if self.path == "/salud":
            if mantenimiento_habilitado():
                self.responder(503, {
                    "aplicacion": "portal-pedidos",
                    "estado": "mantenimiento"
                })
            else:
                self.responder(200, {
                    "aplicacion": "portal-pedidos",
                    "estado": "activo"
                })
            return
        self.responder(404, {"error": "Ruta no encontrada"})

    def log_message(self, formato, *args):
        # Mantiene el log de servidor conciso en las ejecuciones de CI.
        print("%s - %s" % (self.address_string(), formato % args))


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", "8080"))
    print(f"Portal de pedidos disponible en http://localhost:{puerto}")
    ThreadingHTTPServer(("0.0.0.0", puerto), Manejador).serve_forever()
