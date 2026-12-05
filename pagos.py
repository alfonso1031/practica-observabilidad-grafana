import time

from flask import Flask, jsonify, request

from registro import registrar

app = Flask(__name__)


@app.post("/pagar")
def cobrar_pedido():
    datos = request.get_json()
    pedido_id = datos["pedido_id"]
    caso = datos["caso"]
    registrar("pagos", "INFO", "Procesando pago", pedido_id,
              monto=datos["monto"], caso=caso)
    try:
        if caso == "lento":
            time.sleep(2)
            registrar("pagos", "WARNING", "Respuesta de pago lenta", pedido_id,
                      demora_ms=2000, caso=caso)
        if caso == "error":
            raise ValueError("Error simulado al procesar el pago")
        registrar("pagos", "INFO", "Pago aprobado", pedido_id, caso=caso)
        return jsonify(pedido_id=pedido_id, estado="aprobado")
    except ValueError as error:
        registrar("pagos", "ERROR", "Error al procesar pago", pedido_id,
                  caso=caso, error=str(error))
        return jsonify(pedido_id=pedido_id, estado="error"), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8001)
