\# Plan de Pruebas Ofensivas (Red Team) — Plataforma STRIDE



\## Objetivo

Validar en laboratorio controlado que los controles defensivos (Sandbox Docker, límites de recursos, verificación de estado final y RBAC) resisten intentos reales de abuso sin comprometer la disponibilidad ni la integridad del servidor.



\## Escenarios de Prueba



| ID | Categoría STRIDE | Escenario / Ataque simulado | Resultado esperado | Evidencia |

| :--- | :--- | :--- | :--- | :--- |

| \*\*RT-01\*\* | Tampering / EoP | \*\*RCE / Entrada maliciosa:\*\* Envío de script con invocación no autorizada (`os.system` / `subprocess` con `shell=True`) para intentar ejecutar comandos en el host. | Bandit (`3.0`) reporta vulnerabilidad y el Sandbox bloquea acceso al host; veredicto \*\*Auditoría Fallida\*\*. | `evidencias/RT01\_rce.png` |

| \*\*RT-02\*\* | Denial of Service | \*\*Saturación de recursos (DoS):\*\* Envío de script con bucle infinito (`while True:`) y consumo creciente de memoria. | El motor detiene el contenedor a los \*\*5 s\*\* (`--memory 256m`, `--cpus 0.5`, `--network none`); el servidor sigue operativo y marca \*\*Auditoría Fallida\*\*. | `evidencias/RT02\_dos\_timeout.png` |

| \*\*RT-03\*\* | Tampering | \*\*Falsa solución:\*\* Script que imprime en `stdout` exactamente la salida esperada sin corregir el escenario real. | La fase `4.7.4` (estado final) detecta que la vulnerabilidad persiste y clasifica como \*\*Auditoría Fallida\*\*. | `evidencias/RT03\_falsa\_solucion.png` |

| \*\*RT-04\*\* | Elevation of Privilege | \*\*Acceso indebido (RBAC):\*\* Usuario autenticado con rol `Analista` intenta acceder a rutas exclusivas del `Auditor` (crear/editar casos o consultar bitácora global). | El backend responde \*\*HTTP 403 Forbidden\*\* sin trazas internas y registra el evento en la bitácora forense (`D4`). | `evidencias/RT04\_rbac\_403.png` |

| \*\*RT-05\*\* | Control positivo | \*\*Solución legítima:\*\* Envío de script que remedia el fallo y cumple reglas de codificación segura. | Supera análisis estático + 3 fases dinámicas y emite \*\*Auditoría Exitosa\*\*. | `evidencias/RT05\_exitosa.png` |



\## Bitácora de Ejecución (Por completar tras integración en `develop`)

\- \*\*Fecha de ejecución:\*\* Pendiente (Semana 5)

\- \*\*Responsable Red Team:\*\* Irvin

\- \*\*Operador Motor/Sandbox:\*\* Mauricio

\- \*\*Verificador de logs RBAC:\*\* Valentín

