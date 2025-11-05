FROM python:3.14.0-slim@sha256:5cfac249393fa6c7ebacaf0027a1e127026745e603908b226baa784c52b9d99b

COPY aux/ynetd /usr/local/bin/ynetd

RUN useradd ctf

WORKDIR /app
COPY xyz.py .
COPY flag.txt .

USER root
CMD ynetd -lt 15 -d /app -sh y -se y 'python3 /app/xyz.py'
