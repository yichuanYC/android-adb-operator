#!/usr/bin/env bash
# 重连无线调试。配对后换 WiFi/热点时只需重连。
# 用法: adb_reconnect.sh <IP> [PORT]
#   不给 PORT 时，尝试从已连设备读取 tls_port（adb shell dumpsys adb）。
set -euo pipefail

IP=${1:?usage: adb_reconnect.sh <IP> [PORT]}
PORT=${2:-}

if [[ -z "$PORT" ]]; then
  # adb shell 可能失败（无设备/多设备），别让 set -e 吞掉后面的提示。
  PORT=$( (adb shell dumpsys adb 2>/dev/null || true) \
    | awk -F= '/tls_port/ {gsub(/[^0-9]/, "", $2); print $2; exit}' )
fi

if [[ -z "$PORT" ]]; then
  echo "port required: read 'IP 地址和端口' on Settings > Developer options > Wireless debugging" >&2
  exit 1
fi

echo "== connect $IP:$PORT"
adb connect "$IP:$PORT" || true

# adb connect 即使失败也可能返回 0，用 adb devices 的 device 状态判断。
if adb devices | awk '{print $2}' | grep -qx device; then
  echo "== connected"
  adb devices -l
else
  adb devices -l >&2 || true
  echo "not connected: check IP/port, wireless debugging toggle, or pairing" >&2
  exit 1
fi
