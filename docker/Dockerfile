# Runs the shop in a sealed box: code is copied in, no folder from the host is visible.
FROM python:3.12-slim
RUN useradd --create-home --uid 10001 demo
WORKDIR /app
COPY server/requirements.txt server/requirements.txt
RUN pip install --no-cache-dir -r server/requirements.txt
COPY server/ server/
COPY client/html/ client/html/
USER demo
WORKDIR /app/server
ENV FLASK_APP=server.py STATIC_DIR=../client/html DOMAIN=http://localhost:4242
EXPOSE 4242
CMD ["python3", "-m", "flask", "run", "--host=0.0.0.0", "--port=4242"]
