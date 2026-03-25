"""
Mercado Insight — Launcher silencioso (sin ventana CMD).
Ejecutar con doble-clic o desde el acceso directo del escritorio.
  · Si Streamlit ya está corriendo en :8501, simplemente abre el navegador.
  · Si no, lo arranca en background y espera a que esté listo.
"""

import os
import socket
import subprocess
import time
import webbrowser

PORT = 8501
DIR  = os.path.dirname(os.path.abspath(__file__))


def _port_activo(port: int) -> bool:
    """Devuelve True si algo ya está escuchando en localhost:port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("localhost", port)) == 0


# ── Arrancar Streamlit solo si el puerto está libre ─────────────────────────
if not _port_activo(PORT):
    subprocess.Popen(
        [
            "python", "-m", "streamlit", "run", "app.py",
            "--server.port",     str(PORT),
            "--server.headless", "true",
            "--browser.gatherUsageStats", "false",
        ],
        cwd=DIR,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NO_WINDOW,  # sin ventana CMD
    )

    # Esperar hasta 40 s a que Streamlit esté listo
    for _ in range(40):
        if _port_activo(PORT):
            break
        time.sleep(1)

    time.sleep(1)   # margen extra para que Streamlit termine de inicializar

# ── Abrir el navegador ───────────────────────────────────────────────────────
webbrowser.open(f"http://localhost:{PORT}")
