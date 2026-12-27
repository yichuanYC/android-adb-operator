#!/usr/bin/env bash
# 读 UI 节点树：临时打开无障碍总开关让 WebView 暴露节点，dump 完立刻恢复原值。
# 不启用任何无障碍服务，只是让 uiautomator 能看到 WebView 内容。
# 用法: ui_dump.sh [DEVICE_PATH]   默认 /sdcard/ui.xml
set -euo pipefail

OUT=${1:-/sdcard/ui.xml}

# 记住原来的值（0/1），结束时恢复，避免把用户自己开着的无障碍关掉。
prev=$(adb shell settings get secure accessibility_enabled 2>/dev/null | tr -d '\r\n' || true)
[[ "$prev" == "1" ]] || prev=0

restore() {
  adb shell settings put secure accessibility_enabled "$prev" >/dev/null 2>&1 || true
}
trap restore EXIT

adb shell settings put secure accessibility_enabled 1
sleep 0.25

# 先删旧文件，避免 dump 失败时把上一次的结果当成本次结果。
adb shell rm -f "$OUT" >/dev/null 2>&1 || true

msg=$(adb shell uiautomator dump "$OUT" 2>&1 || true)
if ! printf '%s' "$msg" | grep -q 'dumped to'; then
  echo "uiautomator dump failed: $msg" >&2
  exit 1
fi

restore
trap - EXIT

adb shell cat "$OUT"
