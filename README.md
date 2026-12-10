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

Servicio probado con Python, Docker y OpenShift. Despliegue inicial disponible en el proyecto `ebchalacan-dev`, con imagen `ebchalacan/ms-hola:bootstrap` publicada en Docker Hub. `CHAO_URL` llega mediante ConfigMap y este es el único servicio con Route HTTPS.

URL: [probar /hola](https://ms-hola-ebchalacan-dev.apps.rm2.thpm.p1.openshiftapps.com/hola). Respuesta esperada: `hola -> chao`.

El workflow se ejecuta con cada push a `main`. Consulta el resultado de cada ejecución en [GitHub Actions](https://github.com/ebchalacan92/ms-hola-ebchalacan92/actions/workflows/ci-cd.yml). Los cuatro secrets de Actions deben configurarse antes de habilitarlo. CI/CD reemplaza la imagen de arranque por el SHA del commit.

## CI/CD

Cada push a `main` ejecuta dos jobs: `build` construye y prueba el contenedor sin root y publica `ebchalacan/ms-hola:<SHA-del-commit>`; `deploy` aplica los manifiestos con esa misma imagen, espera el rollout y comprueba `/live` y la Route HTTPS.

La prueba de contenedores del job build usa `ebchalacan/ms-chao:bootstrap` como dependencia de prueba. El despliegue real usa el Service `ms-chao` del proyecto, cuya imagen administra el pipeline del otro repositorio. Desplegar primero ms-chao.

Configurar en Settings → Secrets and variables → Actions:

| Secret | Contenido |
| --- | --- |
| `DOCKERHUB_PAT` | Token de Docker Hub con Read & Write |
| `OPENSHIFT_SERVER` | `https://api.rm2.thpm.p1.openshiftapps.com:6443` |
| `OPENSHIFT_TOKEN` | Token de la ServiceAccount `github-deployer` |
| `OPENSHIFT_NAMESPACE` | `ebchalacan-dev` |

La configuración inicial compartida de la ServiceAccount está en el repositorio hermano ms-chao, en `bootstrap/github-deployer.yaml`. Después del arranque inicial, los despliegues se hacen mediante push.

El HPA administra entre una y tres réplicas con objetivo de CPU del 80%; el Deployment no fija `replicas`. `maxSurge: 0` limita el consumo durante actualizaciones y puede causar una interrupción breve cuando hay una sola réplica.

Si el Deployment quedó en cero réplicas, el pipeline solicita una antes de esperar el rollout. Cuando ya hay una o más, conserva el escalado del HPA. La recuperación comprueba que siga en cero al ejecutar `oc scale`, para evitar reducir un escalado concurrente.
