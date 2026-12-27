FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.txt ./
RUN python -m pip install --no-cache-dir --upgrade pip==26.3.1 && \
    python -m pip install --no-cache-dir -r requirements.txt && \
    python -m pip check && \
    python -m pip uninstall -y pip

RUN useradd --create-home --uid 10001 clinic
COPY manage.py ./
COPY config/ ./config/
COPY schedule/ ./schedule/

USER clinic
EXPOSE 8000
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--no-control-socket", "--access-logfile", "-"]
