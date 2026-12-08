#!/bin/bash
# Leg 1: Redis 7.2.5 from source (rootless)
set -x
mkdir -p /tmp/redis-dl && cd /tmp/redis-dl
curl -sL -o redis-7.2.5.tar.gz https://download.redis.io/releases/redis-7.2.5.tar.gz
tar xzf redis-7.2.5.tar.gz && cd redis-7.2.5
make -j$(nproc) redis-server
mkdir -p /home/z/redis/root/usr/bin /home/z/redis/data
cp src/redis-server /home/z/redis/root/usr/bin/
/home/z/redis/root/usr/bin/redis-server --daemonize yes --dir /home/z/redis/data --port 6379
sleep 1
python3 - <<'PY'
import socket
s = socket.socket(); s.settimeout(2); s.connect(('127.0.0.1', 6379))
s.sendall(b'*1\r\n$4\r\nPING\r\n')
print('redis PING ->', s.recv(64).decode().strip())
PY
rc=$?
echo "$rc" > /tmp/env-redis.done
exit $rc
