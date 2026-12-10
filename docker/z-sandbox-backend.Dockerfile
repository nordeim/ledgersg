# P166 — the z-dev-sandbox backend image: the venv leg of the mirror.
# Mirrors docs/setup_leg_venv.sh at BUILD time: python 3.12 (the
# sandbox's own interpreter), the pinned dependency set + the DEV extras
# (pytest/mypy/ruff) from pyproject.toml, the code COPIED in (never
# bind-mounted — the image IS the repo at build).
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DEBIAN_FRONTEND=noninteractive

# libpq + weasyprint's native stack + curl (the healthcheck fallback)
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        libpq-dev \
        libpango-1.0-0 \
        libpangoft2-1.0-0 \
        libharfbuzz0b \
        libffi-dev \
        libjpeg-dev \
        libopenjp2-7-dev \
        curl \
        ca-certificates \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# The code lands at build — a rebuild after a git pull is the deploy.
COPY . /app

# setup_leg_venv.sh's exact contract: the project + the dev extras, so
# pytest/mypy/ruff run INSIDE this container (the mirror's purpose).
RUN pip install --upgrade pip && pip install -e ".[dev]"

# The dev server needs no static collection (development settings serve
# runserver's own static handling); no non-root switch for the dev
# mirror either — the sandbox runs the dev server as the user too.

EXPOSE 8000

CMD ["sh", "-c", "python manage.py check && python manage.py runserver 0.0.0.0:8000"]
