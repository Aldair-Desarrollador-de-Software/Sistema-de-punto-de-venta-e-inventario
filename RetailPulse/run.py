"""Punto de entrada: levanta el servidor y abre el navegador. También es lo que se empaqueta en el .exe."""
from __future__ import annotations

import socket
import threading
import webbrowser

import uvicorn

from app.main import app

HOST = "127.0.0.1"


def free_port(preferred: int = 8000) -> int:
    for port in (preferred, 0):  # si el puerto está ocupado, pide uno libre al sistema
        with socket.socket() as s:
            try:
                s.bind((HOST, port))
                return s.getsockname()[1]
            except OSError:
                continue
    raise RuntimeError("No hay puertos disponibles")


def main() -> None:
    port = free_port()
    url = f"http://{HOST}:{port}"
    print(f"\n  RetailPulse corriendo en {url}")
    print(f"  Documentación de la API:  {url}/docs")
    print("  Usuarios demo: admin / admin123   |   caja / caja123")
    print("  Cierra esta ventana (o Ctrl+C) para detener el servidor.\n")
    threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    uvicorn.run(app, host=HOST, port=port, log_level="info")


if __name__ == "__main__":
    main()
