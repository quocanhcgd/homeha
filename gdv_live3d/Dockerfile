FROM alpine:3.22
RUN apk add --no-cache python3
WORKDIR /opt/gdv
COPY index.html server.py ./
USER nobody
CMD ["python3", "-u", "/opt/gdv/server.py"]
