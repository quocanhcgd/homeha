FROM alpine:3.22
RUN apk add --no-cache python3 py3-yaml
COPY payload.tar.gz /tmp/payload.tar.gz
RUN mkdir -p /opt && tar -xzf /tmp/payload.tar.gz -C /opt && rm /tmp/payload.tar.gz
CMD ["python3", "-u", "/opt/gdv/install.py"]
