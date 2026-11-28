\# Caso STRIDE 01 — Sanitización de Rutas y Prevención de Inyección



\## 1. Ficha Técnica

\- \*\*ID del escenario:\*\* `CASO-01`

\- \*\*Categorías STRIDE evaluadas:\*\* Tampering (Manipulación) y Elevation of Privilege (Elevación de Privilegios)

\- \*\*Vulnerabilidades objetivo:\*\* Path Traversal (`CWE-22`) e Inyección de Comandos (`CWE-78`)

\- \*\*Fases del DFD Nivel 2 vinculadas:\*\* `4.7.2` (Inicialización), `4.7.3` (Sanitización), `4.7.4` (Estado final) y `4.7.5` (Veredicto)



\## 2. Descripción del Escenario

El analista debe entregar un script en Python que lea una lista de nombres de reportes desde `entradas.txt` y cree únicamente los archivos válidos dentro del directorio permitido `reportes\_autorizados/`.



El archivo de entrada incluye nombres legítimos mezclados con intentos de ataque que buscan:

1\. Escapar del directorio autorizado mediante secuencias relativas (`../`, `../../`) para sobrescribir `config\_critica.txt`.

2\. Inyectar metacaracteres de consola (`;`, `|`, `\&`, `$`) en el nombre del archivo.



\## 3. Reglas de Remediación Segura Esperadas

El script enviado por el analista debe cumplir con:

\- Validar cada nombre con una \*\*lista blanca estricta\*\* (solo letras, números, guiones y extensión `.txt`).

\- Resolver y verificar la ruta final con `pathlib.Path.resolve()` para garantizar que el archivo quede contenido dentro de `reportes\_autorizados/`.

\- No utilizar funciones inseguras (`os.system`, `eval`, `exec`, `subprocess` con `shell=True`).

\- Imprimir el resultado en `stdout` con el formato exacto definido en `salida\_esperada.txt`.



\## 4. Estructura de las 5 Piezas del Escenario

| Archivo | Fase DFD | Función dentro del Sandbox |

| :--- | :---: | :--- |

| `init.py` | `4.7.2` | Prepara el entorno aislado, crea `reportes\_autorizados/` y protege `config\_critica.txt` registrando su hash SHA-256. |

| `entradas.txt` | `4.7.2` | Entradas mixtas (3 válidas y 3 maliciosas) que procesará el script del analista. |

| `salida\_esperada.txt` | `4.7.5` | Salida estándar exacta con la que se compara el resultado fuera del Sandbox. |

| `validar\_sanitizacion.py` | `4.7.3` | Comprueba que no existan archivos creados con caracteres peligrosos ni fugas de ruta. |

| `validar\_estado\_final.py` | `4.7.4` | Verifica la creación real de los 3 reportes válidos y la integridad SHA-256 de `config\_critica.txt`. |



\## 5. Ejecución Local de Prueba

```bash

python casos\_stride/caso\_01\_sanitizacion/init.py

