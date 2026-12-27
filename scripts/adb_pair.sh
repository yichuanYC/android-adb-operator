#!/usr/bin/env bash
# 配对并连接 Android 无线调试。
# 用法: adb_pair.sh <IP> <PAIR_PORT> <CODE> [CONNECT_PORT]
# 注意: 配对期间保持「使用配对码配对设备」弹窗打开，直到 adb pair 成功。
set -euo pipefail

IP=${1:?usage: adb_pair.sh <IP> <PAIR_PORT> <CODE> [CONNECT_PORT]}
PAIR_PORT=${2:?}
CODE=${3:?}
CONNECT_PORT=${4:-}

echo "== pair $IP:$PAIR_PORT"
adb pair "$IP:$PAIR_PORT" "$CODE"

if [[ -n "$CONNECT_PORT" ]]; then
  echo "== connect $IP:$CONNECT_PORT"
  adb connect "$IP:$CONNECT_PORT" || true
fi

# adb connect 失败也可能返回 0，用 adb devices 的 device 状态判断。
if adb devices | awk '{print $2}' | grep -qx device; then
  echo "== connected"
  adb devices -l
else
  adb devices -l >&2 || true
  echo "not connected: check code/port, or keep the pairing dialog open until adb pair succeeds" >&2
  exit 1
fi
