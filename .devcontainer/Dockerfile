# Dev Container for data analysis in Python.

# ✅ Slim Python 3.14.5 base image on Debian ("bookworm" = Debian 12)
FROM python:3.14.5-slim-bookworm

# ⚙️ Avoids interactive prompts during apt installs
ENV DEBIAN_FRONTEND=noninteractive

# 🔧 Base system dependencies (compilers for packages without a wheel, HTTPS certificates and git)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ca-certificates \
    git \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# 🗄️ SQL Server ODBC driver: installed ONLY if pyproject.toml has "mssql" in default-groups.
# When you turn that group on or off: Rebuild Container. PostgreSQL and Oracle need nothing here.
# (Microsoft's key goes through a keyring: apt-key no longer exists in Debian 12.)
COPY pyproject.toml /tmp/pyproject.toml
RUN set -eu; \
    if python -c 'import sys, tomllib; g = tomllib.load(open("/tmp/pyproject.toml", "rb"))["tool"]["uv"]["default-groups"]; sys.exit(not (g == "all" or "mssql" in g))'; then \
        apt-get update; \
        apt-get install -y --no-install-recommends curl gnupg; \
        install -d -m 0755 /etc/apt/keyrings; \
        curl -fsSL https://packages.microsoft.com/keys/microsoft.asc -o /tmp/microsoft.asc; \
        gpg --dearmor -o /etc/apt/keyrings/microsoft.gpg /tmp/microsoft.asc; \
        echo "deb [signed-by=/etc/apt/keyrings/microsoft.gpg] https://packages.microsoft.com/debian/12/prod bookworm main" \
            > /etc/apt/sources.list.d/mssql-release.list; \
        apt-get update; \
        ACCEPT_EULA=Y apt-get install -y --no-install-recommends unixodbc-dev msodbcsql17; \
        rm -rf /var/lib/apt/lists/* /tmp/microsoft.asc; \
    fi

# ─────────────────────────────────────────────────────────────────────────────
# 🧰 (OPTIONAL) System packages that real projects have asked for.
#    Uncomment only what your project needs. What you install by hand inside the container
#    is lost when you recreate it; what lives here is not.
# ─────────────────────────────────────────────────────────────────────────────
# Excel with macros or PDF conversion (headless LibreOffice + UNO bridge, which uses the
# system python3, not the one in this image):
# RUN apt-get update && apt-get install -y --no-install-recommends libreoffice-calc python3-uno \
#     && apt-get clean && rm -rf /var/lib/apt/lists/*
#
# Geospatial (only if a dependency has no wheel for your Python version):
# RUN apt-get update && apt-get install -y --no-install-recommends \
#         gdal-bin libgdal-dev libgeos-dev libproj-dev ghostscript \
#     && apt-get clean && rm -rf /var/lib/apt/lists/*
#
# Photo and video metadata:
# RUN apt-get update && apt-get install -y --no-install-recommends libimage-exiftool-perl \
#     && apt-get clean && rm -rf /var/lib/apt/lists/*
#
# External binary, PINNED and VERIFIED (pattern; example with rclone):
#   - version = the current security release (look it up), not the one you remember;
#   - the ARG is named PIN_<TOOL>_VERSION: rclone reads RCLONE_* variables as options,
#     and an ARG named RCLONE_VERSION breaks the build.
# ARG PIN_RCLONE_VERSION=vX.Y.Z
# RUN apt-get update && apt-get install -y --no-install-recommends curl unzip \
#     && curl -fsSLO "https://downloads.rclone.org/${PIN_RCLONE_VERSION}/rclone-${PIN_RCLONE_VERSION}-linux-amd64.zip" \
#     && curl -fsSL "https://downloads.rclone.org/${PIN_RCLONE_VERSION}/SHA256SUMS" \
#         | grep "rclone-${PIN_RCLONE_VERSION}-linux-amd64.zip" | sha256sum -c - \
#     && unzip -q "rclone-${PIN_RCLONE_VERSION}-linux-amd64.zip" \
#     && install -m 0755 "rclone-${PIN_RCLONE_VERSION}-linux-amd64/rclone" /usr/local/bin/ \
#     && rm -rf rclone-* && apt-get clean && rm -rf /var/lib/apt/lists/*

# 📦 Install uv from Astral's official image (pinned version)
COPY --from=ghcr.io/astral-sh/uv:0.11.13 /uv /uvx /bin/