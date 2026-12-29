FROM python:3.12-slim AS base
WORKDIR /app
ENV PYTHONUNBUFFERED=1 MPLBACKEND=Agg
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY coldchain ./coldchain
COPY app.py .
FROM base AS test
COPY tests ./tests
COPY pytest.ini .
COPY agent.py .
COPY knowledge ./knowledge
COPY prompts ./prompts
CMD ["sh", "-c", "python -m compileall -q coldchain app.py agent.py tests && python -m pytest -q --junitxml=/artifacts/junit.xml"]
FROM base AS runtime
EXPOSE 5000
CMD ["waitress-serve", "--listen=0.0.0.0:5000", "--threads=4", "app:app"]
