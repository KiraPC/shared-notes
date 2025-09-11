# Multi-stage build per ottimizzare cache e dimensioni
FROM python:3.13-slim AS dependencies

# Installa dipendenze di sistema necessarie per compilazione
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Crea directory per le dipendenze
WORKDIR /build

# IMPORTANTE: Copia SOLO requirements.txt per massimizzare cache hit
# Se requirements.txt non cambia, questo layer sarà cachato
COPY requirements.txt .

# Installa dipendenze Python - questo layer sarà cachato finché requirements.txt non cambia
RUN pip install --user --no-cache-dir --disable-pip-version-check -r requirements.txt

# Stage finale - runtime ottimizzato
FROM python:3.13-slim AS runtime

# Installa solo le dipendenze runtime (no gcc/g++)
RUN apt-get update && apt-get install -y \
    curl \
    libpq5 \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Crea utente non-root per sicurezza
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Crea directory app
WORKDIR /app

# Copia dipendenze Python dal builder stage
COPY --from=dependencies /root/.local /home/appuser/.local

# Assicurati che i binari installati dall'utente siano nel PATH
ENV PATH=/home/appuser/.local/bin:$PATH

    # Ottimizzazione: copia file di configurazione prima del codice app
    # Questi cambiano meno spesso del codice principale
    COPY --chown=appuser:appuser requirements.txt .

    # Copia struttura app (directory per directory per cache granulare)
    COPY --chown=appuser:appuser app/ app/

    # Copia file principali per ultimo (cambiano più spesso)
    COPY --chown=appuser:appuser main.py .

# Cambia all'utente non-root
USER appuser

# Cambia all'utente non-root
USER appuser

# Expose port
EXPOSE 8001

# Health check ottimizzato
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8001/health/ || exit 1

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
