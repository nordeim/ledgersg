# P166 — the z-dev-sandbox backend image: the venv leg of the mirror.
# Mirrors docs/setup_leg_venv.sh at BUILD time: python 3.12 (the
# sandbox's own interpreter), the pinned dependency set + the DEV extras
# (pytest/mypy/ruff) from pyproject.toml, the code COPIED in (never
# bind-mounted — the image IS the repo at build).
# P167: the base is postgres:17-trixie — the cycle prompt's explicit
# ask (mirroring this Debian-13-trixie sandbox; the image carries PG 17
# client/server for the dev toolchain AND trixie's own python3). The
# stock image ships python3 for its entrypoint hooks but NOT pip/venv —
# the apt block below adds them (the honest mirror of
# docs/setup_leg_venv.sh). Digest live-verified against Docker Hub.
FROM postgres:17-trixie@sha256:97fb53376be3e4fb1a8a61421daa69dcc3bf2fa39bda3259f5245f9a455af1a9

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DEBIAN_FRONTEND=noninteractive

# python3-venv/pip (the venv leg) + libpq + weasyprint's native stack +
# curl (the healthcheck fallback) + ripgrep (the tree's security gates
# shell out to `rg`, present on CI's runners — P273 refresh find)
RUN apt-get update && apt-get install -y --no-install-recommends \
        python3-venv \
        python3-pip \
        build-essential \
        libpq-dev \
        libpango-1.0-0 \
        libpangoft2-1.0-0 \
        libharfbuzz0b \
        libffi-dev \
        libjpeg-dev \
        libopenjp2-7-dev \
        curl \
        ripgrep \
        ca-certificates \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*


WORKDIR /app

# The code lands at build — a rebuild after a git pull is the deploy.
COPY . /app

# setup_leg_venv.sh's exact contract: the project + the dev extras, so
# pytest/mypy/ruff run INSIDE this container (the mirror's purpose).
# setup_leg_venv.sh's exact contract, in the trixie image's python3:
# the venv + the project + the dev extras, so pytest/mypy/ruff run
# INSIDE this container (the mirror's purpose).
RUN python3 -m venv /opt/venv && \
    /opt/venv/bin/pip install --upgrade pip && \
    /opt/venv/bin/pip install -e ".[dev]"
ENV PATH="/opt/venv/bin:$PATH"

# The dev server needs no static collection (development settings serve
# runserver's own static handling); no non-root switch for the dev
# mirror either — the sandbox runs the dev server as the user too.

EXPOSE 8000

# P176: the beat-row seeder runs before the dev server (the compose's
# own command — mirrored here for a bare `docker run`); idempotent at
# every boot. The /repo-scripts mount (compose) or a bind of the repo
# scripts provides the script; a missing script skips the seed with a
# clear message rather than dying (the dev server must still serve).
CMD ["sh", "-c", "python manage.py check && (test -f /repo-scripts/seed_beat_tasks.py && python /repo-scripts/seed_beat_tasks.py || echo '[z-sandbox] seed_beat_tasks.py not mounted - skipping the beat-row seed (the compose mounts it at /repo-scripts)') && python manage.py runserver 0.0.0.0:8000"]
