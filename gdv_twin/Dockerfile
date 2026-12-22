FROM python:3.12-alpine
RUN pip install --no-cache-dir websocket-client==1.8.0
WORKDIR /app
COPY server.py index.html fixtures.json /app/
ENV PYTHONUNBUFFERED=1
CMD ["python","/app/server.py"]
