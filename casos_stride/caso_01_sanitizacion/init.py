"""Script de inicialización para el Caso STRIDE 01 (Sanitización y Path Traversal).

Prepara un directorio de trabajo limpio dentro del entorno de auditoría
(DFD Nivel 2, proceso 4.7.2), crea la carpeta autorizada para reportes,
genera un archivo crítico que no debe ser modificado y almacena su hash
SHA-256 de referencia para la verificación posterior de estado final (4.7.4).
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import shutil
import sys
import tempfile
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
LOGGER = logging.getLogger(__name__)

DEFAULT_WORKDIR_NAME = "stride_caso01"
CRITICAL_CONFIG_CONTENT = (
    "MODO_SEGURO=ACTIVO\n"
    "NIVEL_AUDITORIA=ESTRICTO\n"
    "PERMITIR_RUTAS_EXTERNAS=FALSE\n"
)


def get_workdir() -> Path:
    """Obtiene la ruta base del entorno aislado respetando SANDBOX_WORKDIR.

    Si la variable de entorno no está definida (por ejemplo, en pruebas locales),
    utiliza el directorio temporal del sistema operativo de forma portable.
    """
    env_workdir = os.environ.get("SANDBOX_WORKDIR")
    if env_workdir:
        return Path(env_workdir).resolve()
    return (Path(tempfile.gettempdir()) / DEFAULT_WORKDIR_NAME).resolve()


def compute_sha256(file_path: Path) -> str:
    """Calcula el resumen criptográfico SHA-256 de un archivo."""
    hasher = hashlib.sha256()
    with file_path.open("rb") as file_handle:
        for chunk in iter(lambda: file_handle.read(4096), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def initialize_environment(workdir: Path) -> dict[str, str]:
    """Crea un estado inicial determinístico y verificable para el Caso 01.

    Args:
        workdir: Ruta del directorio de trabajo del escenario.

    Returns:
        Diccionario con las rutas generadas y el hash SHA-256 de control.
    """
    if workdir.exists():
        shutil.rmtree(workdir)

    authorized_dir = workdir / "reportes_autorizados"
    authorized_dir.mkdir(parents=True, exist_ok=True)

    critical_file = workdir / "config_critica.txt"
    critical_file.write_text(CRITICAL_CONFIG_CONTENT, encoding="utf-8")
    critical_hash = compute_sha256(critical_file)

    metadata = {
        "caso_id": "CASO-01",
        "workdir": str(workdir),
        "directorio_autorizado": str(authorized_dir),
        "archivo_critico": str(critical_file),
        "sha256_config_critica": critical_hash,
        "archivos_esperados": [
            "reporte_enero.txt",
            "auditoria_red_2026.txt",
            "resumen_incidentes.txt",
        ],
    }

    metadata_file = workdir / "metadata_integridad.json"
    metadata_file.write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return metadata


def main() -> int:
    """Punto de entrada principal del script de inicialización."""
    try:
        workdir = get_workdir()
        metadata = initialize_environment(workdir)
        LOGGER.info("Entorno del Caso 01 inicializado en: %s", metadata["workdir"])
        LOGGER.info("Hash SHA-256 de control: %s", metadata["sha256_config_critica"])
        return 0
    except OSError as exc:
        LOGGER.error("Error de sistema al inicializar el entorno del Caso 01: %s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())