import json
import os
import time
from datetime import datetime, timezone

import requests


def registrar(servicio, nivel, mensaje, pedido_id, **datos):
    registro = {
        "fecha": datetime.now(timezone.utc).isoformat(),
        "servicio": servicio,
        "nivel": nivel,
        "mensaje": mensaje,
        "pedido_id": pedido_id,
        **datos,
    }
    linea = json.dumps(registro, ensure_ascii=False)
    print(linea, flush=True)
    # Enviar el mismo JSON a Loki para consultarlo desde Grafana.
    contenido = {"streams": [{
        "stream": {"app": "pedidos", "servicio": servicio},
        "values": [[str(time.time_ns()), linea]],
    }]}
    try:
        requests.post(os.getenv("LOKI_URL", "http://loki:3100") + "/loki/api/v1/push",
                      json=contenido, timeout=1).raise_for_status()
    except requests.RequestException as error:
        print(f"No se pudo enviar el registro a Loki: {error}", flush=True)
