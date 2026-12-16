# Reproducible environment for the ProgFeed LLM-feedback reanalysis pipeline.
FROM python:3.12.3-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Install dependencies first for efficient layer caching
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy pipeline code, configuration, and one-click entrypoint
COPY run_all.py .
COPY src/ ./src/
COPY configs/ ./configs/

RUN mkdir -p /app/data/processed /app/reports/figures /app/results

# One-click execution of data fetch, statistical inference, ETL benchmark, figures & logs
CMD ["python", "run_all.py", "--skip-pdf"]
