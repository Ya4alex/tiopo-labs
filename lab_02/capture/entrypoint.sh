#!/bin/sh
# Захват HTTP-трафика стенда: поднимаем tcpdump на время повтора
# E2E-шагов (replay.sh через curl), сохраняем pcap + текстовый дамп
# + лог запросов в /capture (bind-mounted в lab_02/artifacts/traffic).
set -eu

DIR="${CAPTURE_DIR:-/capture}"
API="${API_URL:-http://app:8000}"
PORT="$(echo "$API" | sed -n 's/.*:\([0-9][0-9]*\).*/\1/p')"
PORT="${PORT:-8000}"
mkdir -p "$DIR"

echo "[capture] tcpdump on :$PORT -> $DIR/traffic.pcap" >&2
tcpdump -i eth0 -s 0 -w "$DIR/traffic.pcap" "tcp port $PORT" 2>/dev/null &
CAP_PID=$!
sleep 1

echo "[capture] replay E2E requests to $API" >&2
sh /work/replay.sh > "$DIR/replay.log" 2>&1 || {
    echo "[capture] replay failed, see replay.log" >&2
}

# Даём FIN/ACK долететь, гасим tcpdump корректно (SIGINT — flush pcap).
sleep 2
kill -INT "$CAP_PID" 2>/dev/null || true
wait "$CAP_PID" 2>/dev/null || true

tcpdump -nn -r "$DIR/traffic.pcap" > "$DIR/packets.txt" 2>/dev/null || true
echo "[capture] done: $DIR/{traffic.pcap,packets.txt,replay.log}" >&2
