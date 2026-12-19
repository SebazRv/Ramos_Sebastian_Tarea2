# S2 – CI/CD con modo mantenimiento

**Repositorio:** `Apellido_Nombre_Tarea2`  
**Base:** proyecto de ejemplo de la Semana 1, portal de pedidos en Python.

## Objetivo
Se incorpora `MAINTENANCE_MODE` al endpoint `/salud`. Si la variable está ausente o vale `false`, el servicio devuelve HTTP 200 y `estado: activo`. Si vale `true`, devuelve HTTP 503 y `estado: mantenimiento`.

## Estructura
- `app/main.py`: servidor HTTP y lógica del endpoint.
- `tests/test_main.py`: conserva las pruebas originales de tiempo de respuesta y añade pruebas del modo mantenimiento y del endpoint.
- `.github/workflows/ci.yml`: ejecuta pruebas, empaqueta la aplicación validada, publica un artefacto, lo recupera en otro job y comprueba el endpoint sin volver a empaquetar.

## Ejecución local
```powershell
python -m compileall -q app tests
python -m unittest discover -s tests -v
$env:MAINTENANCE_MODE = "false"
python app/main.py
```
En otra terminal:
```powershell
curl.exe -i http://localhost:8080/salud
```
Para probar mantenimiento, detener el servidor y ejecutar:
```powershell
$env:MAINTENANCE_MODE = "true"
python app/main.py
```
La respuesta esperada es HTTP 503 con `estado: mantenimiento`.

## Evidencias solicitadas en GitHub Actions
Ejecutar manualmente el workflow dos veces desde **Actions → Tarea 2 - CI y entrega verificada → Run workflow**:
1. `maintenance_mode = true`: las pruebas unitarias deben pasar; el job `comprobacion_entrega` debe fallar porque el endpoint devuelve 503.
<img width="415" height="125" alt="image" src="https://github.com/user-attachments/assets/2e88fed9-8e35-4366-a51f-6518ba7769d9" />
https://github.com/SebazRv/Ramos_Sebastian_Tarea2/actions/runs/50527268018
   
2. `maintenance_mode = false`: ambos jobs deben finalizar correctamente.
<img width="941" height="256" alt="image" src="https://github.com/user-attachments/assets/3f27081b-7837-4ebb-893f-8c36307fd648" />
https://github.com/SebazRv/Ramos_Sebastian_Tarea2/actions/runs/50528131045


Pegar aquí los enlaces reales:
- Ejecución con mantenimiento `true` (entrega falla): **[PEGAR URL]**
- Ejecución con mantenimiento `false` (entrega correcta): **[PEGAR URL]**

## Explicación
Las pruebas unitarias pueden pasar con mantenimiento activado porque verifican que la aplicación responde correctamente según la configuración: HTTP 503 y estado `mantenimiento`. Sin embargo, la comprobación de entrega exige que `/salud` esté disponible con HTTP 200 y estado `activo`. Por eso la validación funcional de entrega falla aunque las pruebas unitarias sean correctas.

## Estado final
Ejecutar y dejar la última ejecución con `MAINTENANCE_MODE=false`. No se requiere despliegue en Azure.
