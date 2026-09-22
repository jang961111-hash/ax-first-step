FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOST=0.0.0.0 PORT=7860 AX_LIVE_ENABLED=0
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --uid 1000 --create-home learner
COPY --chown=learner:learner . .
USER learner
EXPOSE 7860
CMD ["python", "app.py"]
