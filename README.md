# Práctica de observabilidad con Grafana y Loki

Ejemplo de una aplicación distribuida con dos servicios sencillos en Python. El servicio de **pedidos** envía una solicitud HTTP al servicio de **pagos**. Ambos generan registros JSON y los envían a Loki; Grafana permite consultarlos.

La herramienta seleccionada de la consulta teórica es **Grafana**, junto con Loki para almacenar los logs. Esta práctica se centra en registros: usa el identificador del pedido para relacionar eventos, pero no implementa trazas distribuidas ni métricas.

## Requisitos

- Docker Desktop instalado y en ejecución, con Docker Compose.
- Puertos locales 3000 y 8000 disponibles.
- Conexión a internet para descargar las imágenes la primera vez.

## Instalación y ejecución

```bash
git clone https://github.com/alfonso1031/practica-observabilidad-grafana.git
cd practica-observabilidad-grafana
docker compose up --build -d
docker compose ps
```

Espere unos segundos a que Grafana y Loki terminen de iniciar. Los contenedores son `pedidos`, `pagos`, `loki` y `grafana`. Pedidos escucha en el puerto 8000 y Grafana en el 3000; pagos se comunica con pedidos por la red interna de Compose.

## Probar los casos

Abra estas direcciones en el navegador, una por una:

| Caso | Dirección | Resultado esperado |
|---|---|---|
| Pago correcto | http://localhost:8000/pedidos/101?caso=normal | Respuesta `aprobado` y registros INFO. |
| Pago lento | http://localhost:8000/pedidos/102?caso=lento | Respuesta `aprobado` después de al menos 2 segundos y registros WARNING. |
| Error simulado | http://localhost:8000/pedidos/103?caso=error | Respuesta HTTP 502 y registros ERROR en ambos servicios. |

El identificador se puede cambiar en la URL para probar otros pedidos. El monto es fijo en 25 para mantener el ejemplo sencillo. Los campos de cada registro incluyen la fecha, el servicio, el nivel, el mensaje y `pedido_id`; según el caso se añaden el monto, la duración o el error.

## Ver los registros en Grafana

1. Abra http://localhost:3000 e inicie sesión con usuario `admin` y contraseña `admin`. Si Grafana pide cambiar la contraseña en el primer ingreso, puede hacerlo o escoger **Skip** para esta práctica local.
2. Abra **Explore** en el menú lateral. La fuente **Loki** ya está configurada.
3. Seleccione el modo **Code** y consulte todos los registros con:

   ```logql
   {app="pedidos"} | json
   ```

4. Seleccione un intervalo reciente, por ejemplo **Last 15 minutes**, y pulse **Run query**. Para filtrar los casos puede usar:

   ```logql
   {app="pedidos"} | json | nivel="WARNING"
   {app="pedidos"} | json | nivel="ERROR"
   {app="pedidos"} | json | pedido_id="103"
   ```

En el caso 103 se encuentran el error de pagos y el error registrado por pedidos con el mismo identificador. En el caso lento, `demora_ms` y `duracion_ms` ayudan a observar dónde se presentó la espera.

### Capturas de la ejecución

Las imágenes muestran la consulta de Grafana después de ejecutar los casos de ejemplo.

![Registros de pedidos y pagos en Grafana](capturas/grafana-registros.png)

![Filtro de errores en Grafana](capturas/grafana-errores.png)

## Prueba de integración

Con los contenedores iniciados y Python 3 instalado en la máquina, ejecute:

```bash
python -m unittest prueba_integracion
```

La prueba consulta el servicio de pedidos para verificar el resultado normal, la demora y el error. Para revisar la salida de los contenedores también puede ejecutar `docker compose logs pedidos pagos`.

## Detener la práctica

```bash
docker compose down
```

Los datos de Loki no se guardan en un volumen en esta demostración; al eliminar los contenedores se pierden los registros. Las credenciales y la configuración son exclusivamente para uso local de la práctica.

## Referencias

- [Documentación de Grafana](https://grafana.com/docs/grafana/latest/)
- [Documentación de Grafana Loki](https://grafana.com/docs/loki/latest/)
