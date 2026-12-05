import os
import time

import requests
from flask import Flask, jsonify, request

from registro import registrar

app = Flask(__name__)
PAGOS_URL = os.getenv("PAGOS_URL", "http://pagos:8001")


@app.get("/pedidos/<pedido_id>")
def crear_pedido(pedido_id):
    caso = request.args.get("caso", "normal")
    if caso not in ("normal", "lento", "error"):
        return jsonify(error="Use normal, lento o error"), 400

    inicio = time.monotonic()
    registrar("pedidos", "INFO", "Pedido recibido", pedido_id, monto=25, caso=caso)
    try:
        respuesta = requests.post(f"{PAGOS_URL}/pagar", json={
            "pedido_id": pedido_id, "monto": 25, "caso": caso,
        }, timeout=6)
        respuesta.raise_for_status()
        duracion_ms = round((time.monotonic() - inicio) * 1000)
        if duracion_ms >= 1500:
            registrar("pedidos", "WARNING", "Pago con latencia alta", pedido_id,
                      duracion_ms=duracion_ms, caso=caso)
        registrar("pedidos", "INFO", "Pedido completado", pedido_id,
                  duracion_ms=duracion_ms, caso=caso)
        return jsonify(pedido_id=pedido_id, estado="aprobado", duracion_ms=duracion_ms)
    except requests.RequestException as error:
        registrar("pedidos", "ERROR", "No se pudo completar el pago", pedido_id,
                  caso=caso, error=str(error))
        return jsonify(pedido_id=pedido_id, estado="error", mensaje="Falló el pago"), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
