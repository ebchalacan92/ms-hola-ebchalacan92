# ms-hola

Servicio Python que consulta a `ms-chao`. No requiere paquetes externos.

| Petición | Respuesta |
| --- | --- |
| `GET /hola` | `200 hola -> chao` cuando la dependencia responde `chao` |
| `GET /live` | `200 ok`, independiente de ms-chao |
| `GET /hola` con dependencia no disponible | `502 ms-chao no disponible` |
| Otra ruta GET | `404 not found` |

## Ejecutar en Windows

Primero iniciar `ms-chao` en el puerto `8001`. En otra terminal:

```powershell
$env:PORT = '8000'
$env:CHAO_URL = 'http://localhost:8001'
python main.py
```

Desde otra terminal: `curl.exe http://localhost:8000/hola`.

`CHAO_URL` es obligatoria: debe contener la URL base sin `/chao`. El código agrega ese endpoint. `PORT` es opcional y vale `8000` por defecto. Las llamadas no usan proxy y tienen un timeout de socket de tres segundos; la resolución DNS del sistema puede tardar más si el nombre deja de existir.

## Ambos contenedores en una red local

Construir antes la imagen de `ms-chao` desde su propia carpeta. Desde esta carpeta:

```powershell
docker build -t bit-ms-hola:local .
docker network create bit-proyecto-local
docker run -d --rm --name bit-ms-chao-local --network bit-proyecto-local --network-alias ms-chao bit-ms-chao:local
docker run --rm --name bit-ms-hola-local --network bit-proyecto-local -p 127.0.0.1:8000:8000 -e CHAO_URL=http://ms-chao:8000 bit-ms-hola:local
```

Probar `curl.exe http://localhost:8000/hola`. Al terminar, detener `bit-ms-hola-local` con Ctrl+C; ejecutar `docker stop bit-ms-chao-local` y `docker network rm bit-proyecto-local`.

La imagen corre sin root, no escribe archivos y admite UID arbitrario.

## Estado

Implementación local probada. Los manifiestos en `k8s/` están preparados, pendientes de validación en OpenShift. La imagen `ebchalacan/ms-hola:bootstrap` del Deployment aún no está publicada: publicarla o reemplazarla por un tag existente antes de aplicar. Workflow CI/CD pendiente. No hay despliegue remoto todavía. `CHAO_URL` llega mediante ConfigMap y este es el único servicio con Route HTTPS.
