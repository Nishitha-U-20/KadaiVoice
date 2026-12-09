FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    TZ=Asia/Kolkata \
    KADAI_DB_PATH=/app/data/kadaivoice.db

WORKDIR /app
RUN useradd --create-home --uid 1000 kadai && mkdir -p /app/data && chown -R kadai:kadai /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY --chown=kadai:kadai . .
USER kadai
EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:8501/_stcore/health').status==200 else 1)"

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
