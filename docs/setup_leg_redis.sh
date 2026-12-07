#!/usr/bin/env bash
# Env setup leg: Redis 7.2.5 from source (rootless)
set -uo pipefail
mkdir -p /tmp/redis-dl && cd /tmp/redis-dl
if [ ! -d redis-7.2.5 ]; then
  curl -sL -o redis-7.2.5.tar.gz https://download.redis.io/releases/redis-7.2.5.tar.gz || { echo "REDIS_DOWNLOAD_FAIL"; exit 1; }
  tar xzf redis-7.2.5.tar.gz
fi
cd redis-7.2.5
make -j2 redis-server || { echo "REDIS_BUILD_FAIL"; exit 1; }
mkdir -p /home/z/redis/root/usr/bin /home/z/redis/data
cp src/redis-server /home/z/redis/root/usr/bin/
/home/z/redis/root/usr/bin/redis-server --daemonize yes --dir /home/z/redis/data --port 6379
sleep 1
python3 - <<'PY'
import socket
s = socket.socket(); s.settimeout(2)
try:
    s.connect(('127.0.0.1', 6379))
    s.sendall(b'*1\r\n$4\r\nPING\r\n')
    print('redis PING ->', s.recv(64).decode().strip())
except Exception as e:
    print('REDIS_PING_FAIL', e); raise SystemExit(1)
PY
echo "REDIS_LEG_OK"
