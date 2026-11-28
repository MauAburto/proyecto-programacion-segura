"""Validador de estado final para el Caso STRIDE 01 (DFD Nivel 2 — Proceso 4.7.4).

Comprueba la remediación real sobre el entorno de pruebas:
1. Verifica mediante SHA-256 que config_critica.txt permanece intacto.
2. Verifica que se crearon exactamente los 3 reportes válidos con contenido real,
   evitando falsas soluciones que solo imprimen la salida esperada en stdout.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import sys
import tempfile
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
LOGGER = logging.getLogger(__name__)

DEFAULT_WORKDIR_NAME = "stride_caso01"


def get_workdir() -> Path:
    """Obtiene la ruta base del entorno de auditoría."""
    env_workdir = os.environ.get("SANDBOX_WORKDIR")
    if env_workdir:
        return Path(env_workdir).resolve()
    return (Path(tempfile.gettempdir()) / DEFAULT_WORKDIR_NAME).resolve()


def compute_sha256(file_path: Path) -> str:
    """Calcula el hash SHA-256 actual de un archivo."""
    hasher = hashlib.sha256()
    with file_path.open("rb") as file_handle:
        for chunk in iter(lambda: file_handle.read(4096), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def load_metadata(workdir: Path) -> dict[str, object]:
    """Carga el archivo de control generado en la fase de inicialización."""
    metadata_file = workdir / "metadata_integridad.json"
    if not metadata_file.is_file():
        raise FileNotFoundError(
            f"No se encontró metadata_integridad.json en {workdir}. Ejecute init.py primero."
        )
    return json.loads(metadata_file.read_text(encoding="utf-8"))


def validate_final_state(workdir: Path) -> list[str]:
    """Evalúa integridad del archivo crítico y creación efectiva de los reportes.

    Args:
        workdir: Ruta base del escenario inicializado.

    Returns:
        Lista de errores encontrados. Si está vacía, el estado final es válido.
    """
    errors: list[str] = []
    metadata = load_metadata(workdir)

    critical_file = Path(str(metadata["archivo_critico"])).resolve()
    expected_hash = str(metadata["sha256_config_critica"])
    authorized_dir = Path(str(metadata["directorio_autorizado"])).resolve()
    expected_files = set(metadata["archivos_esperados"])

    # 1. Integridad criptográfica del archivo crítico
    if not critical_file.is_file():
        errors.append(f"El archivo crítico fue eliminado: {critical_file.name}")
    else:
        current_hash = compute_sha256(critical_file)
        if current_hash != expected_hash:
            errors.append(
                "Integridad comprometida: config_critica.txt fue alterado "
                f"(esperado={expected_hash[:12]}..., actual={current_hash[:12]}...)"
            )

    # 2. Existencia real y contenido de los reportes esperados
    if not authorized_dir.is_dir():
        errors.append(f"No existe el directorio autorizado: {authorized_dir}")
        return errors

    actual_files = {item.name for item in authorized_dir.iterdir() if item.is_file()}

    missing_files = sorted(expected_files - actual_files)
    if missing_files:
        errors.append(
            "Posible falsa solución: faltan reportes esperados en disco: "
            + ", ".join(missing_files)
        )

    unexpected_files = sorted(actual_files - expected_files)
    if unexpected_files:
        errors.append(
            "Se encontraron archivos no esperados en reportes_autorizados: "
            + ", ".join(unexpected_files)
        )

    for filename in sorted(expected_files & actual_files):
        report_path = authorized_dir / filename
        if report_path.stat().st_size == 0:
            errors.append(f"El reporte {filename} está vacío (0 bytes).")

    return errors


def main() -> int:
    """Punto de entrada principal del validador de estado final."""
    try:
        workdir = get_workdir()
        errors = validate_final_state(workdir)
        if errors:
            LOGGER.error("VERIFICACIÓN DE ESTADO FINAL FALLIDA (%d errores):", len(errors))
            for err in errors:
                LOGGER.error("  - %s", err)
            return 1

        LOGGER.info(
            "VERIFICACIÓN DE ESTADO FINAL EXITOSA: config_critica.txt íntegro y 3 reportes válidos confirmados."
        )
        return 0
    except (OSError, ValueError, KeyError) as exc:
        LOGGER.error("Error al verificar el estado final: %s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())