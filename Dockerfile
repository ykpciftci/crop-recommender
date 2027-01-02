FROM python:3.14-slim

WORKDIR /app

COPY pyproject.toml .

COPY src/ ./src/

COPY scripts/ ./scripts

RUN pip install -e .

RUN python scripts/download_data.py

EXPOSE 8000

CMD ["uvicorn", "croprec.api:app", "--host", "0.0.0.0", "--port", "8000"]
