# Base mínima: menos programas = menos cosas que un atacante pueda aprovechar
FROM python:3.12-slim

# Python no intenta escribir archivos .pyc (el disco será de solo lectura)
# y muestra la salida al instante (para que el motor la lea completa)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Usuario sin privilegios, sin carpeta personal y sin shell para iniciar sesión
RUN useradd --uid 1000 --no-create-home --shell /usr/sbin/nologin sandbox \
    && pip uninstall -y pip

# Carpeta donde se monta el script del alumno
WORKDIR /sandbox

# Desde aquí todo corre como usuario normal, nunca como root
USER 1000:1000

CMD ["python", "/sandbox/script.py"]
