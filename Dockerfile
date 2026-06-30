FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
COPY api ./api

ENV HOST=0.0.0.0
ENV PORT=8000

EXPOSE 8000

CMD ["python", "-m", "api.app"]

