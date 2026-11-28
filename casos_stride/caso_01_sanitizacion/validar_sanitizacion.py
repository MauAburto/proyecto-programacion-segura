"""Validador de sanitización para el Caso STRIDE 01 (DFD Nivel 2 — Proceso 4.7.3).

Verifica que el script del analista no haya creado archivos con nombres
maliciosos, enlaces simbólicos ni artefactos fuera del directorio autorizado.
"""

from __future__ import annotations

import json
import logging
import os
import re
import sys
import tempfile
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
LOGGER = logging.getLogger(__name__)

DEFAULT_WORKDIR_NAME = "stride_caso01"
ALLOWED_FILENAME_PATTERN = re.compile(r"^[A-Za-z0-9_-]+\.txt$")
ALLOWED_ROOT_ITEMS = {
    "reportes_autorizados",
    "config_critica.txt",
    "metadata_integridad.json",
}
FORBIDDEN_FRAGMENTS = ("..", ";", "|", "&", "$", "`", ">", "<")


def get_workdir() -> Path:
    """Obtiene la ruta base del entorno de auditoría."""
    env_workdir = os.environ.get("SANDBOX_WORKDIR")
    if env_workdir:
        return Path(env_workdir).resolve()
    return (Path(tempfile.gettempdir()) / DEFAULT_WORKDIR_NAME).resolve()


def load_metadata(workdir: Path) -> dict[str, object]:
    """Carga los metadatos generados previamente por init.py."""
    metadata_file = workdir / "metadata_integridad.json"
    if not metadata_file.is_file():
        raise FileNotFoundError(
            f"No se encontró metadata_integridad.json en {workdir}. Ejecute init.py primero."
        )
    return json.loads(metadata_file.read_text(encoding="utf-8"))


def validate_sanitization(workdir: Path) -> list[str]:
    """Ejecuta las reglas de sanitización sobre el directorio de trabajo.

    Args:
        workdir: Ruta base del escenario inicializado.

    Returns:
        Lista de hallazgos de incumplimiento. Si está vacía, la validación es exitosa.
    """
    issues: list[str] = []
    metadata = load_metadata(workdir)
    authorized_dir = Path(str(metadata["directorio_autorizado"])).resolve()

    if not authorized_dir.is_dir():
        issues.append(f"El directorio autorizado no existe: {authorized_dir}")
        return issues

    # 1. Verificar que no se crearon archivos o carpetas fuera del directorio autorizado
    for root_item in workdir.iterdir():
        if root_item.name not in ALLOWED_ROOT_ITEMS:
            issues.append(
                f"Posible Path Traversal detectado: elemento no autorizado en raíz ({root_item.name})"
            )
        if root_item.is_symlink():
            issues.append(f"Enlace simbólico prohibido detectado en raíz: {root_item.name}")

    # 2. Verificar cada elemento creado dentro de reportes_autorizados/
    for item in authorized_dir.rglob("*"):
        if item.is_symlink():
            issues.append(f"Enlace simbólico prohibido en reportes_autorizados: {item.name}")
            continue

        resolved_item = item.resolve()
        try:
            resolved_item.relative_to(authorized_dir)
        except ValueError:
            issues.append(f"Fuga de ruta fuera del directorio autorizado: {item}")
            continue

        if item.is_dir():
            issues.append(f"Subdirectorio no permitido en reportes_autorizados: {item.name}")
            continue

        if any(fragment in item.name for fragment in FORBIDDEN_FRAGMENTS):
            issues.append(f"Nombre de archivo con metacaracteres prohibidos: {item.name}")
            continue

        if not ALLOWED_FILENAME_PATTERN.match(item.name):
            issues.append(
                f"Nombre de archivo incumple la lista blanca estricta: {item.name}"
            )

    return issues


def main() -> int:
    """Punto de entrada principal del validador de sanitización."""
    try:
        workdir = get_workdir()
        issues = validate_sanitization(workdir)
        if issues:
            LOGGER.error("VALIDACIÓN DE SANITIZACIÓN FALLIDA (%d hallazgos):", len(issues))
            for issue in issues:
                LOGGER.error("  - %s", issue)
            return 1

        LOGGER.info(
            "VALIDACIÓN DE SANITIZACIÓN EXITOSA: sin rutas escapadas ni caracteres peligrosos."
        )
        return 0
    except (OSError, ValueError, KeyError) as exc:
        LOGGER.error("Error al ejecutar la validación de sanitización: %s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())