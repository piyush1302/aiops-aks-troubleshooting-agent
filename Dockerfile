FROM python:3.11-slim

WORKDIR /app
COPY pyproject.toml .
COPY src/ src/
RUN pip install --no-cache-dir . && useradd -u 10001 -m agentuser
USER 10001

ENTRYPOINT ["aks-triage"]
